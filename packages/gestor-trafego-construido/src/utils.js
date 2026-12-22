'use strict';

const crypto = require('node:crypto');

function agoraIso(valor) {
  if (typeof valor === 'function') return valor();
  if (typeof valor === 'string' && valor) return valor;
  return new Date().toISOString();
}

// Formato numerico brasileiro por tipo de campo, volta 15: texto
// 1.234 e 12.345 em contagem inteira e em dinheiro e milhar
// brasileiro, 1234 e 12345, nunca unidade nem centavo silencioso.
// Decimal com virgula, 1.234,56 e 1,5, continua decimal. Decimal
// com ponto em campo de taxa, ctr 1.234 e frequencia 1.5, continua
// decimal pelo tipo taxa. Formato americano com milhar e decimal,
// 1,234.56 e 1234.56, continua pelo ramo proprio. Valor valido
// comum nao muda de magnitude em silencio.
function numero(valor, padrao = 0, tipo = 'geral') {
  if (valor === null || valor === undefined || valor === '') return padrao;
  if (typeof valor === 'number') return Number.isFinite(valor) ? valor : padrao;
  let texto = String(valor).trim().replace(/R\$\s*/i, '').replace(/%/g, '').replace(/\s/g, '');
  if (/^-?\d{1,3}(?:,\d{3})+\.\d+$/.test(texto)) texto = texto.replace(/,/g, '');
  else if (texto.includes(',')) texto = texto.replace(/\./g, '').replace(',', '.');
  else if (tipo !== 'taxa' && /^-?[1-9]\d{0,2}(?:\.\d{3})+$/.test(texto)) texto = texto.replace(/\./g, '');
  const n = Number(texto);
  return Number.isFinite(n) ? n : padrao;
}

function inteiro(valor, padrao = 0) {
  return Math.round(numero(valor, padrao, 'contagem'));
}

function centavos(valor) {
  if (valor === null || valor === undefined || valor === '') return null;
  if (typeof valor === 'object' && Number.isFinite(valor.centavos)) return Math.round(valor.centavos);
  return Math.round(numero(valor, 0, 'dinheiro') * 100);
}

function divisaoSegura(a, b) {
  if (!b) return null;
  return a / b;
}

function arredondar(valor, casas = 2) {
  if (valor === null || valor === undefined || !Number.isFinite(valor)) return null;
  const fator = 10 ** casas;
  return Math.round(valor * fator) / fator;
}

function idEstavel(prefixo, partes) {
  const base = partes.map((p) => String(p ?? '')).join('|');
  const hash = crypto.createHash('sha256').update(base).digest('hex').slice(0, 16);
  return `${prefixo}_${hash}`;
}

// Homoglifo nao muda a palavra: cirilico, grego, largura cheia e
// alfanumerico matematico viram a letra latina equivalente antes de
// qualquer trava, em segredo, pix, wake, tracking, fila e autocriacao.
// A copia normalizada serve so para deteccao, o original nao e alterado.
const CONFUNDIVEIS = {
  'а': 'a', 'е': 'e', 'о': 'o', 'р': 'p', 'с': 'c', 'у': 'y', 'х': 'x',
  'і': 'i', 'ї': 'i', 'ј': 'j', 'ѕ': 's', 'һ': 'h', 'ԁ': 'd', 'м': 'm',
  'н': 'h', 'т': 't', 'к': 'k', 'в': 'b', 'г': 'r', 'з': '3', 'л': 'n',
  'α': 'a', 'β': 'b', 'γ': 'y', 'δ': 'd', 'ε': 'e', 'ζ': 'z', 'η': 'n',
  'ι': 'i', 'κ': 'k', 'μ': 'u', 'ν': 'v', 'ο': 'o', 'ρ': 'p', 'τ': 't',
  'υ': 'u', 'χ': 'x', 'ω': 'w', 'π': 'n', 'ı': 'i', 'ſ': 's', 'ℓ': 'l',
};
// Digito unicode de qualquer script nao muda o numero, volta 4: bloco
// decimal Nd inteiro vira digito ascii pela base zero do script, NFKC
// cobre largura cheia, matematico, sobrescrito, subscrito e cercado
// comum, e cercado negativo, duplo cercado e tecla emoji entram pela
// forma. A lista de bases e a tabela Unicode de digitos decimais.
const BASES_DIGITOS_UNICODE = [
  0x30, 0x660, 0x6f0, 0x7c0, 0x966, 0x9e6, 0xa66, 0xae6, 0xb66, 0xbe6,
  0xc66, 0xce6, 0xd66, 0xde6, 0xe50, 0xed0, 0xf20, 0x1040, 0x1090,
  0x17e0, 0x1810, 0x1946, 0x19d0, 0x1a80, 0x1a90, 0x1b50, 0x1bb0,
  0x1c40, 0x1c50, 0xa620, 0xa8d0, 0xa900, 0xa9d0, 0xa9f0, 0xaa50,
  0xabf0, 0xff10, 0x104a0, 0x10d30, 0x11066, 0x110f0, 0x11136,
  0x111d0, 0x112f0, 0x11450, 0x114d0, 0x11650, 0x116c0, 0x11730,
  0x118e0, 0x11950, 0x11c50, 0x11d50, 0x11da0, 0x11f50, 0x16a60,
  0x16ac0, 0x16b50, 0x1d7ce, 0x1d7d8, 0x1d7e2, 0x1d7ec, 0x1d7f6,
  0x1e140, 0x1e2f0, 0x1e4f0, 0x1e950, 0x1fbf0,
];
function normalizarDigitosUnicode(valor) {
  let texto = String(valor || '').normalize('NFKC')
    .replace(/[\ufe0e\ufe0f\u20e3]/g, '')
    .replace(/[\u20d0-\u20f0]/g, '');
  texto = [...texto].map((c) => {
    const codigo = c.codePointAt(0);
    for (const base of BASES_DIGITOS_UNICODE) {
      if (codigo >= base && codigo <= base + 9) return String(codigo - base);
    }
    if (codigo >= 0x24f5 && codigo <= 0x24fe) return String(codigo - 0x24f4);
    if (codigo >= 0x24eb && codigo <= 0x24f4) return String(codigo - 0x24ea);
    if (codigo === 0x1f51f) return '10';
    return c;
  }).join('');
  return texto;
}

function normalizarConfundiveis(valor) {
  return normalizarDigitosUnicode(valor)
    .replace(/[\u200b-\u200d\ufeff\u2060\u00ad]/g, '')
    .split('')
    .map((c) => CONFUNDIVEIS[c] || CONFUNDIVEIS[c.toLowerCase()] || c)
    .join('');
}

function normalizarTexto(valor) {
  return normalizarConfundiveis(valor).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim();
}


// Taxonomia de conceito sensivel bilingue por radical, volta 15:
// dinheiro e cobranca, checkout e faturamento, documento
// financeiro, saldo e credito, cofre e login signin sao a mesma
// cabeca sensivel em texto, campo e URL, compartilhada pelos tres
// detectores de texto e pela chave de campo. Cabeca com valor
// depois bloqueia independente do conector antes dela, estado sem
// valor passa e estado com valor bloqueia. Complemento benigno e
// categoria comum, utilidade, documento civil, objeto e evento,
// politica e controle, aplicativo e duracao, destino publico,
// ferramenta, design, qualificador temporario, canal e expressao:
// cabeca com complemento passa sem valor extra e bloqueia com
// banana e abc123 depois do complemento. Mencao comum nao vira
// segredo so por cabeca sensivel.
const TAXONOMIA_CONCEITO_SENSIVEL = {
  dinheiro_cobranca: 'cobranca cobrancas charge charges charging billing faturamento faturamentos invoice invoices fatura faturas dinheiro money',
  checkout: 'checkout checkouts',
  documento_financeiro: 'boleto boletos extrato extratos recibo recibos comprovante comprovantes receipt receipts statement statements bill bills fiscal fiscais nfe nfce danfe',
  saldo_credito: 'saldo saldos balance balances credito creditos credit credits debito debitos debit debits',
  cofre: 'vault vaults cofre cofres',
  login_signin: 'signin signins signup signups login logins logout logouts',
  instrumento_pagamento: 'cvv cvc iban swift bic routing cartao cartoes card cards pix',
  transferencia_deposito: 'transferencia transferencias transfer transfers deposito depositos deposit deposits ted doc saque saques withdrawal withdrawals retirada retiradas remessa remessas remittance remittances',
  emprestimo_financiamento: 'emprestimo emprestimos loan loans financiamento financiamentos financing mortgage mortgages hipoteca hipotecas',
  folha_salario: 'salario salarios salary salaries payroll vencimento vencimentos remuneracao remuneracoes wage wages income renda rendas earnings earning ganho ganhos',
  certificado: 'certificado certificados certificate certificates certidao certidoes diploma diplomas',
  agencia_cheque: 'agencia agencias agency agencies cheque cheques checks',
  imposto_tributo: 'imposto impostos tax taxes tributo tributos taxation tarifa tarifas fee fees taxa taxas',
  titulo_credito: 'duplicata duplicatas promissoria promissorias',
  autenticacao: 'authorization authorizations autorizacao autorizacoes authentication autenticacao authentications',
  documento_identidade: 'cpf cnpj rg passaporte passaportes passport passports identidade identidades cnh biometria biometrias biometric biometrics puk puks habilitacao habilitacoes ssn nascimento birth prontuario prontuarios carteirinha carteirinhas license licenses licence licences licenca licencas',
  documento_trabalhista_social: 'ctps pis pasep nis nit sus',
  financeiro_identificador: 'honorario honorarios irpf darf overdraft overdrafts digitavel digitaveis',
  processo_mention: 'balanceamento balanceamentos tokenizacao tokenizacoes',
  folha_beneficio: 'folha folhas pensao pensoes pension pensions aposentadoria aposentadorias retirement beneficio beneficios benefit benefits holerite holerites contracheque contracheques payslip payslips paycheck paychecks fgts inss previdencia previdencias seguridade',
  reembolso_estorno: 'reembolso reembolsos refund refunds cashback cashbacks estorno estornos chargeback chargebacks restituicao restituicoes ressarcimento ressarcimentos indenizacao indenizacoes indemnity compensacao compensacoes',
  comissao_encargo: 'comissao comissoes commission commissions juros juro interest multa multas fine fines penalidade penalidades encargo encargos anuidade anuidades mensalidade mensalidades dividendo dividendos dividend dividends provento proventos rendimento rendimentos yield yields',
  // Documento e identificador por categoria ampla, volta 19:
  // veiculo, registro fiscal e licenca, identidade eleitoral e
  // estrangeira, saude, matricula, tributo do mei e seguro sao a
  // mesma cabeca sensivel com valor antes ou depois, nao nome
  // solto da lista do auditor.
  veiculo_identificador: 'renavam renavams placa placas chassi chassis imei imeis serial serials vin vins crlv crlvs crv dut atpv',
  registro_licenca: 'inscricao inscricoes alvara alvaras ein eins itin itins voter voters medicare medicaid matricula matriculas apolice apolices crea oab coren',
  saude_documento: 'laudo laudos atestado atestados',
};
const CABECAS_TAXONOMIA_SENSIVEL = new Set(
  Object.values(TAXONOMIA_CONCEITO_SENSIVEL).join(' ').split(' '),
);
const RADICAIS_TAXONOMIA_SENSIVEL = [
  'cobranc', 'faturament', 'checkout', 'bolet', 'extrat', 'recib',
  'comprovant', 'receipt', 'statement', 'invoic', 'charg', 'billing',
  'sald', 'credit', 'debit', 'vault', 'cofr', 'signin', 'signup',
  'transferenc', 'deposit', 'emprestim', 'financiament', 'salari',
  'certificad', 'certidao', 'agenc', 'chequ', 'impost', 'tribut',
  'duplicat', 'promissori', 'withdraw', 'mortgag', 'hipotec',
  'authoriz', 'autorizac', 'authenticat', 'autenticac', 'passaport',
  'passport', 'remess', 'retirad', 'remunerac', 'venciment', 'tarif',
  'diplom', 'saqu', 'fiscal', 'pensao', 'pension', 'aposentador',
  'benefici', 'holerit', 'contrachequ', 'payslip', 'paycheck',
  'previdenc', 'reembols', 'refund', 'cashback', 'estorn',
  'chargeback', 'restitui', 'ressarc', 'indeniz', 'compensac',
  'comiss', 'commission', 'dividend', 'provent', 'rendiment',
  'biometr', 'habilitac', 'penalidad', 'mensalidad', 'anuidad',
  'honorari', 'prontuari', 'carteirinh', 'balanceament', 'tokenizac', 'overdraft',
  'renavam', 'inscric', 'alvara', 'apolice', 'laudo', 'atestado', 'chassi',
];
function conceitoSensivelToken(token) {
  const texto = String(token || '');
  if (CABECAS_TAXONOMIA_SENSIVEL.has(texto)) return true;
  return RADICAIS_TAXONOMIA_SENSIVEL.some((radical) => texto.startsWith(radical)
    && texto.length > radical.length
    && /^[a-z]{1,4}$/.test(texto.slice(radical.length)));
}
const COMPLEMENTOS_BENIGNOS_CATEGORIA = {
  utilidade: 'luz agua telefone celular energia eletrica gas internet aluguel condominio mensalidade escola faculdade curso academia transporte onibus metro gasolina combustivel mercado farmacia hospital clinica dentista veterinario esgoto saneamento conta contas',
  documento_civil: 'nota notas titulo titulos trabalho motorista identidade nascimento casamento obito eleitor reservista militar profissional diploma certificado historico registro conclusao habilitacao curso course completion visual brasileiro brasileira nacional capitalizacao morte vida invalidez',
  objeto_evento: 'aniversario visita praca parque terapia cinema video foto fotos fotografia ensaio musica livro jogo game holiday ferias natal festa reuniao aula palestra congresso exposicao museu teatro show partida futebol treino consulta exame areia voo estudo estudos carreira acao corte rodape transito papel sulfite despesa despesas expense expenses',
  politica_controle: 'policy politica economy economia control controle management gestao rules regras guideline guidelines diretriz diretrizes regulation regulacao governance governanca compliance conformidade security seguranca privacy privacidade quality qualidade risk risco change mudanca monetaria fiscal',
  aplicativo: 'app aplicativo application',
  duracao: 'length duracao tempo limite limit timeout period periodo cycle ciclo frequency frequencia faixa range fechamento abertura retencao qualificacao vida util',
  metrica_complemento: 'rate taxa count contagem total quantidade valor value amount montante number numero revenue receita faturamento conversao conversion clique click',
  assunto_topico: 'assunto tema topico',
  cabecalho_complemento: 'header cabecalho',
  destino_local: 'biblioteca catalogo museu arquivo universidade portal suporte ajuda atendimento recepcao secretaria portaria entrada saida estadio arena ginasio campus escola faculdade colegio hospital clinica loja empresa escritorio email cliente clientes',
  qualificador_publico: 'interno interna internos internas externo externa externos externas publico publica comum geral central livre gratuito gratuita gratis',
  ferramenta_objeto: 'carro moto casa porta portao garagem bicicleta reserva copia duplicata',
  movel_objeto: 'armario gaveta estante escrivaninha cofre',
  design_layout: 'grid layout flex column coluna row linha gap gutter border container breakpoint spacing padding margin margem radius raio shadow sombra font fonte fontes grade typography color cor cores spacing elevacao elevation opacidade opacity contraste contrast alinhamento alignment altura height largura width tamanho size borda bordas espacamento tipografia',
  qualificador_temporario: 'interino interina temporario temporaria provisorio provisoria passageiro passageira eventual substituto substituta simples',
  canal_expressao: 'vista prazo parcelado parcelas installment installments cash dinheiro online offline digital virtual presencial remoto hibrido vivo viva',
  qualificador_financeiro: 'bruto bruta brutos brutas liquido liquida liquidos liquidas recorrente recorrentes operacional operacionais financeira financeiras financeiro financeiros comercial comerciais gross net devedor credor especial consignado imobiliario eletronica eletronico bancaria bancario bancarias bancarios administrativo administrativa pessoal veiculo veiculos municipal estadual federal capital caixa familiar officer composto composta compostos compostas simples alimenticia alimenticias',
  posicao_estado: 'baixo baixa baixos baixas alto alta altos altas abaixo acima dentro fora minimo minima maximo maxima inferior superior zerado zerada zerados zeradas vencido vencida vencidos vencidas',
  campo_estado: 'status situacao estado tipo categoria origem fonte canal',
  conector_ingles: 'afim afins conexo conexos conexa conexas vinculado vinculados vinculada vinculadas ligado ligados ligada ligadas associado associados associada associadas correlato correlatos correlata correlatas atinente atinentes about regarding concerning pertaining relating referring towards toward onto upon within without across behind beyond concerning between entre',
  verbo_comum: 'fecha fecham abre abrem mexe mexem envolve envolvem toca tocam afeta afetam prefere preferem aceita aceitam usa usam quer querem gosta gostam paga pagam recebe recebem envia enviam manda mandam faz fazem oferece oferecem trabalha trabalham vende vendem compra compram utiliza utilizam respondeu responderam responde respondem chegou chegaram saiu sairam entrou entraram ligou ligaram chamou chamaram pediu pediram comprou compraram vendeu venderam pagou pagaram recebeu receberam enviou enviaram mandou mandaram initiate initiated iniciar iniciado iniciada inicio begin start started comeco comecado',
  preco_assinatura: 'precos preco pricing prices price planos plano assinatura assinaturas subscription subscriptions mensal anual semestral trimestral semanal diario diaria mensalidade',
  sessao_institucional: 'plenaria ordinaria extraordinaria solene deliberativa legislativa municipal estadual federal camara assembleia conselho audiencia julgamento tribunal',
  saude_foto: 'saude sangue fotos foto fotografia ensaio',
  contabil: 'devedor credor',
  residencia: 'residencia domicilio',
  produto_pagamento: 'pre pago prepago pospago',
  relatorio_documento: 'report relatorio sheet return declaracao',
  plano_qualificador: 'empresarial familiar individual coletivo premium basico essencial completo',
  periodo_qualificador: 'mensal mensais anual anuais semanal semanais diario diaria diarios diarias trimestral trimestrais semestral semestrais quinzenal quinzenais bimestral bimestrais monthly yearly weekly daily quarterly',
  estado_pago: 'pago paga pagos pagas paid',
  conteudo_topico: 'manual manuais tutorial tutoriais guia guias artigo artigos podcast podcasts palestra palestras treinamento treinamentos workshop workshops curso cursos aula aulas live lives seminario seminarios conferencia conferencias webinar webinars video videos livro livros ebook ebooks apostila apostilas mentoria mentorias checklist checklists roteiro roteiros resumo resumos imersao imersoes bootcamp bootcamps masterclass masterclasses planilha planilhas template templates entrevista entrevistas documentario documentarios formacao formacoes capacitacao capacitacoes especializacao especializacoes graduacao graduacoes congresso congressos simposio simposios meetup meetups summit summits encontro encontros jornada jornadas trilha trilhas modulo modulos licao licoes coaching mentorship course courses class classes lesson lessons lecture lectures seminar seminars conference conferences training trainings guide guides book books article articles documentary documentaries summary summaries script scripts spreadsheet spreadsheets interview interviews immersion immersions',
  processo_objeto: 'carga cargas rede redes servidor servidores trafego contabil contabeis accounting',
};
const COMPLEMENTO_BENIGNO_TOKENS = new Set(
  Object.values(COMPLEMENTOS_BENIGNOS_CATEGORIA).join(' ').split(' '),
);
const COMPLEMENTO_CATEGORIA_POR_TOKEN = new Map();
for (const [categoria, tokens] of Object.entries(COMPLEMENTOS_BENIGNOS_CATEGORIA)) {
  for (const token of tokens.split(' ')) {
    if (!COMPLEMENTO_CATEGORIA_POR_TOKEN.has(token)) COMPLEMENTO_CATEGORIA_POR_TOKEN.set(token, []);
    COMPLEMENTO_CATEGORIA_POR_TOKEN.get(token).push(categoria);
  }
}
function complementoBenignoToken(token) {
  return COMPLEMENTO_BENIGNO_TOKENS.has(String(token || ''));
}
// Complemento benigno so na cabeca certa, volta 16: destino local
// so libera link, url, endereco e acesso, utilidade so cabeca de
// cobranca e conta, documento civil so carteira e certificado,
// design so tokens, ferramenta e movel so chave, sessao
// institucional so sessao, saude e foto so plano, banco e sessao.
// Valor disfarcado de complemento, como senha biblioteca, token
// biblioteca, saldo biblioteca, cobranca biblioteca e checkout
// biblioteca, bloqueia. Mencao comum na cabeca certa passa sem
// valor extra e bloqueia com banana e abc123 depois.
function complementoBenignoParaCabeca(token, cabecaBruta) {
  const textoToken = String(token || '');
  const categorias = COMPLEMENTO_CATEGORIA_POR_TOKEN.get(textoToken) || [];
  const cabeca = String(cabecaBruta || '').split(/[^a-z0-9]+/).filter(Boolean)[0] || '';
  // Mencao comum provada por par, volta 17: password policy,
  // password rules, access control, token economy, session
  // length, billing cycle, wallet app, balance sheet e session
  // cookie sao frase composta registrada. O mesmo complemento
  // generico depois de outra cabeca forte, como senha politica,
  // loan policy, balance app e token aplicativo, e valor e
  // bloqueia. Valor extra depois do par continua bloqueando.
  const paresProvados = {
    password: ['policy', 'rules', 'control'],
    passwords: ['policy', 'rules'],
    access: ['control'],
    token: ['economy'],
    session: ['length', 'cookie', 'cookies', 'timeout', 'duration'],
    sessao: ['cookie', 'cookies', 'duracao'],
    billing: ['cycle'],
    cobranca: ['ciclo'],
    wallet: ['app', 'aplicativo'],
    carteira: ['app', 'aplicativo'],
    balance: ['sheet'],
    authorization: ['header'],
    autorizacao: ['cabecalho'],
    auth: ['header', 'cabecalho'],
    reembolso: ['despesa', 'despesas'],
    refund: ['expense', 'expenses'],
    multa: ['transito'],
    folha: ['papel', 'sulfite', 'pagamento', 'salary', 'payroll'],
    pensao: ['morte', 'alimenticia', 'alimenticias'],
    routing: ['number', 'numero'],
  };
  if ((paresProvados[cabeca] || []).includes(textoToken)) return true;
  // Complemento de conteudo nunca libera cabeca sensivel em ordem
  // direta, volta 19, forte ou fraca, mesmo quando o mesmo token
  // tambem e objeto, evento ou utilidade em outra categoria, como
  // saldo mentoria, conta curso, plano checklist e sessao
  // palestra. So forma de topico, complemento de cabeca e
  // complemento sobre cabeca, passa sem valor e bloqueia com
  // valor, para qualquer complemento de conteudo plausivel.
  if (categorias.includes('conteudo_topico')) return false;
  const linkDestino = ['link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'address', 'acesso', 'acessos', 'access', 'verificacao', 'confirmacao', 'autenticacao', 'verification', 'confirmation', 'authentication'];
  const financeiro = conceitoSensivelToken(cabeca)
    || ['pagamento', 'pagamentos', 'payment', 'payments', 'conta', 'contas', 'account', 'accounts', 'banco', 'bancos', 'bank', 'banks', 'carteira', 'carteiras', 'wallet', 'wallets', 'plano', 'planos', 'plan', 'plans', 'assinatura', 'assinaturas', 'subscription', 'subscriptions', 'receita', 'revenue', 'faturamento', 'nota', 'notas', 'titulo', 'titulos', 'documento', 'documentos'].includes(cabeca);
  const documento = ['carteira', 'carteiras', 'certificado', 'certificados', 'certificate', 'certificates', 'comprovante', 'comprovantes', 'titulo', 'titulos', 'diploma', 'diplomas', 'documento', 'documentos', 'nota', 'notas', 'fiscal', 'certidao', 'certidoes', 'identidade', 'passaporte', 'passport'].includes(cabeca);
  const sessao = ['sessao', 'sessoes', 'session', 'sessions'].includes(cabeca);
  // Cabeca fraca e mencao comum, volta 17: link, acesso,
  // documento, nota, titulo, plano, conta, banco, carteira,
  // sessao e assinatura aceitam complemento generico de
  // politica, aplicativo, qualificador publico e verbo sem
  // valor extra. Cabeca forte de credencial, instrumento,
  // financeiro e identidade nunca e liberada por esse
  // complemento generico, senha, token, cvv, iban, pix, saldo,
  // cobranca, checkout, authorization, loan, balance, chave e
  // tokens incluidos. Categoria especifica provada da cabeca,
  // como utilidade em conta, design em tokens, ferramenta em
  // chave e saldo devedor, continua valendo abaixo.
  const cabecaFraca = linkDestino.includes(cabeca)
    || ['documento', 'documentos', 'nota', 'notas', 'titulo', 'titulos', 'plano', 'planos', 'plan', 'plans', 'conta', 'contas', 'account', 'accounts', 'banco', 'bancos', 'bank', 'banks', 'carteira', 'carteiras', 'wallet', 'wallets', 'sessao', 'sessoes', 'session', 'sessions', 'assinatura', 'assinaturas', 'subscription', 'subscriptions'].includes(cabeca);
  const credencialForte = ['senha', 'senhas', 'password', 'passwords', 'token', 'tokens', 'codigo', 'codigos', 'code', 'codes', 'credencial', 'credenciais', 'credential', 'credentials', 'segredo', 'segredos', 'secret', 'secrets', 'pix', 'cvv', 'cvc', 'iban', 'swift', 'bic', 'routing', 'cpf', 'cnpj', 'rg', 'cnh', 'puk', 'authorization', 'autorizacao', 'authentication', 'autenticacao', 'auth', 'chave', 'chaves'].includes(cabeca);
  return categorias.some((categoria) => {
    if (categoria === 'destino_local') return linkDestino.includes(cabeca);
    if (categoria === 'utilidade') return ['conta', 'contas', 'fatura', 'faturas', 'cobranca', 'cobrancas', 'pagamento', 'pagamentos', 'plano', 'planos', 'assinatura', 'assinaturas', 'cartao', 'cartoes', 'boleto', 'boletos', 'mensalidade', 'mensalidades', 'anuidade', 'anuidades'].includes(cabeca);
    if (categoria === 'documento_civil') return documento || financeiro || (['titulo', 'titulos'].includes(textoToken) && ['token', 'tokens'].includes(cabeca));
    if (categoria === 'objeto_evento') return sessao || linkDestino.includes(cabeca) || ['cartao', 'cartoes', 'card', 'cards', 'banco', 'bancos', 'bank', 'banks', 'plano', 'planos', 'plan', 'plans', 'nota', 'notas', 'titulo', 'titulos', 'documento', 'documentos', 'multa', 'multas', 'folha', 'folhas'].includes(cabeca);
    if (categoria === 'ferramenta_objeto' || categoria === 'movel_objeto') return ['chave', 'chaves', 'cartao', 'cartoes'].includes(cabeca) || (textoToken === 'copia' && cabeca === 'pix');
    if (categoria === 'design_layout') return ['token', 'tokens', 'cartao', 'cartoes', 'botao', 'botoes', 'pagina', 'paginas', 'fundo', 'texto', 'container', 'titulo', 'titulos', 'linha', 'linhas'].includes(cabeca);
    if (categoria === 'qualificador_financeiro' || categoria === 'posicao_estado' || categoria === 'contabil') return financeiro;
    if (categoria === 'preco_assinatura') return linkDestino.includes(cabeca) || ['plano', 'planos', 'plan', 'plans', 'assinatura', 'assinaturas', 'subscription', 'subscriptions', 'cobranca', 'cobrancas', 'checkout', 'fatura', 'faturas', 'pagamento', 'pagamentos'].includes(cabeca);
    if (categoria === 'sessao_institucional') return sessao;
    if (categoria === 'saude_foto') return sessao || ['plano', 'planos', 'banco', 'bancos', 'bank', 'banks'].includes(cabeca);
    if (categoria === 'residencia') return ['comprovante', 'comprovantes'].includes(cabeca);
    if (categoria === 'produto_pagamento') return ['cartao', 'cartoes', 'card', 'cards', 'plano', 'planos'].includes(cabeca);
    if (categoria === 'relatorio_documento') return financeiro || documento || linkDestino.includes(cabeca);
    if (categoria === 'plano_qualificador') return ['plano', 'planos', 'plan', 'plans', 'assinatura', 'assinaturas'].includes(cabeca)
      || (financeiro && !credencialForte);
    // Periodo e estado pago, volta 18: contracheque mensal, pensao
    // mensal, comissao paga e dividendo pago sao mencao financeira
    // comum sem valor extra. Cabeca forte de credencial com periodo
    // ou pago continua valor disfarcado e bloqueia.
    if (categoria === 'periodo_qualificador' || categoria === 'estado_pago') return financeiro && !credencialForte;
    // Complemento de conteudo, volta 18: manual, tutorial, guia,
    // artigo, podcast, palestra, treinamento e workshop nunca
    // liberam cabeca forte depois dela, em nenhuma ordem cabeca
    // mais complemento. So forma de topico, manual de senha, guia
    // de pix e podcast de balance, passa sem valor extra. Cabeca
    // fraca com conteudo continua mencao comum.
    if (categoria === 'conteudo_topico') return false;
    if (categoria === 'processo_objeto') return ['balanceamento', 'balanceamentos', 'balance', 'tokenizacao', 'tokenizacoes'].includes(cabeca);
    if (categoria === 'politica_controle' || categoria === 'aplicativo'
      || categoria === 'qualificador_publico' || categoria === 'verbo_comum') return cabecaFraca;
    if (categoria === 'duracao') return sessao || cabecaFraca
      || (financeiro && !credencialForte)
      || ['billing', 'cobranca', 'cobrancas', 'token', 'tokens', 'link', 'links', 'acesso', 'acessos'].includes(cabeca);
    if (categoria === 'metrica_complemento') return (financeiro || cabecaFraca) && !credencialForte;
    if (categoria === 'assunto_topico') return cabecaFraca;
    if (categoria === 'cabecalho_complemento') return ['authorization', 'autorizacao', 'auth', 'token', 'tokens'].includes(cabeca);
    if (categoria === 'qualificador_temporario') return cabecaFraca || ['chave', 'chaves', 'senha', 'senhas', 'token', 'tokens', 'codigo', 'codigos', 'credencial', 'credenciais'].includes(cabeca);
    if (categoria === 'canal_expressao') return !credencialForte && (financeiro || cabecaFraca);
    if (categoria === 'campo_estado' || categoria === 'conector_ingles') return true;
    return false;
  });
}

// Falha fechada, 18/12/2026: a trava principal nao e lista de proibido.
// Forma desconhecida com cara de credencial bloqueia, campo desconhecido
// com valor de token bloqueia, e so excecao provada libera. Cada excecao
// tem escopo, dono, teste e registro em docs/EXCECOES-PROVADAS.md.
const EXCECOES_PROVADAS = [
  { nome: 'palavra_chave e keyword', escopo: 'nome exato de campo do coletor, valor em forma de nome ou slug provado e continua varrido', dono: 'Kael', teste: 'tests/excecao-estreita.test.js e suite anterior do coletor', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'url, pagina e landing_page', escopo: 'nome exato de campo de destino, valor so em URL limpa na forma provada', dono: 'Kael', teste: 'tests/excecao-estreita.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'parametro utm e click id em URL', escopo: 'nome exato de parametro de query, valor so vocabulario URL provado como Google e BlackFriday2026, codigo curto desconhecido bloqueia a URL inteira', dono: 'Kael', teste: 'tests/excecao-estreita.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'email em campo provado', escopo: 'email limpo so em objeto so de contato provado, sem nenhum irmao, pai ou ancestral fora da allowlist de contato com campo e valor provados, email em texto livre e mailto bloqueiam sempre', dono: 'Kael', teste: 'tests/frente-b-volta5.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'id interno gerado', escopo: 'prefixo interno exato com hash hexadecimal de 16 caracteres, estado do wake aceita o proprio id gerado', dono: 'Kael', teste: 'tests/excecao-estreita.test.js e npm run demo', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'arquivo de dados com extensao conhecida', escopo: 'nome slug ou com data e extensao csv, json, md, txt ou pdf', dono: 'Kael', teste: 'fixtures/legitimos-falha-fechada.json', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'campo de nome e identificador do dominio', escopo: 'campanha, conta, cliente e afins so em forma de nome, slug, data, enum ou id provada por campo', dono: 'Kael', teste: 'tests/excecao-estreita.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'telefone, whatsapp, email e cnpj em campo proprio', escopo: 'valor so na forma exata do proprio campo, email com numero no local ou dominio aceito so em objeto so de contato provado sem irmao fora da allowlist de contato, fora dele telefone, cpf e cnpj bloqueiam', dono: 'Kael', teste: 'tests/excecao-estreita.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'URL limpa na forma provada', escopo: 'esquema, host, usuario, caminho, query e fragmento so em rotas e vocabulario provados, caixa alta legitima e palavra com ano aceitas, segmento desconhecido e qualquer token depois de rota sensivel como magic-link, sign-in, recover, confirmation, verification, validate, activation, invitation, forgot, oauth, sso, redeem, claim, onboard, setup, reset, confirmar, convite e login bloqueiam a URL inteira, rota restrita como register, confirm-email, payment, checkout, contrato, proposta, orcamento, documento, arquivo, private, privado, admin, painel, dashboard, conta, perfil, usuario, cliente, pagamento, assinaturas, subscription, subscriptions, payments, plano, planos, plan, plans, financeiro, pedido, pedidos, compra, venda, portal, account, profile, customer, user e order com palavra depois bloqueia, magic-link ajuda, fragmento depois de rota sensivel e palavra em subdominio ou usuario antes de reset ou de rota comum bloqueiam salvo host ou usuario provado, rota publica exata provada como login ajuda, reset senha, confirmar email, convite equipe, acesso portal e auth google passa, palavra comum publica provada como portal noticias, profile publico, customer stories, user guide, compra guia, venda guia, plano basico, planos premium, plan free, plans pro, subscription monthly, payments pix, profile joao, customer depoimentos, user joao, compra segura, plano mensal, planos anual, subscription annual, payments boleto, payments cartao, payments card, profile maria, user maria, customer historias, customer cases, plano empresarial e planos familiar passa sem token sensivel, e produto azul passa, subscription semestral, plano semestral e subscription quarterly passa sem token sensivel, e palavra restrita depois de rota restrita como profile admin, user admin, customer private, payments checkout e plano contrato bloqueia, camelCase userAdmin, profileAdmin, customerPrivate, paymentsCheckout e planoContrato bloqueia, subscription e plano quinzenal e bimestral passa sem token sensivel, cabeca publica noticias, blog, artigo, pagina, home, site, loja, produto e servico com Admin, Private, Checkout e Contrato depois em camelCase bloqueia, e plano e subscription trimestrais, semestrais e mensais, profile public, user manual, servicos consultoria e sobre empresa passa sem token sensivel, palavra restrita ou sensivel fora do inicio do caminho em camelCase, hifen ou barra bloqueia por posicao estrutural com qualquer cabeca publica antes, restrita so passa sozinha, no inicio com seguinte publico provado ou em sequencia publica exata registrada como acesso portal, confirmar conta, ajuda login e reset senha, e plano vitalicio, subscription lifetime, servicos mentoria, noticias recentes, servico instalacao, site institucional, cursos online, eventos online, parceiros loja, termos uso, catalogo produtos, planoMensal, profilePublic e userManual passa sem token sensivel', dono: 'Kael', teste: 'tests/frente-b-volta13.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'slug de campanha em texto livre', escopo: 'palavras minusculas com hifen ou sublinhado e ano ou numero curto, token com grupo de digitos bloqueia', dono: 'Kael', teste: 'fixtures/legitimos-falha-fechada.json', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'data, hora, dinheiro e percentual em texto', escopo: 'formas exatas de data, hora, reais e percentual, agrupamento de cpf, cnpj e telefone bloqueia', dono: 'Kael', teste: 'fixtures/legitimos-falha-fechada.json', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'contexto de credencial com estado comum', escopo: 'palavra de contexto seguida so de estado comum provado como expirado, configurado ou revogado, cupom ou voucher vencido, expirado, ativo ou de desconto e codigo de desconto ou promocional com valor registrado, e frase benigna exata chave fenda, chave fenda numero2, chave casa, acesso livre, acesso gratuito, acesso publico, tokens design, tokens cor, tokens cor azul, tokens design azul, chave fenda pequena, chave inglesa pequena, codigo aberto e codigo fonte aberto sem valor extra passam, codigo vencido ou expirado com valor bloqueia, chave boca pequena, chave de boca pequena, tokens tipografia e tokens espacamento sem valor extra passam, chave boca ajustavel, chave boca fixa, tokens tipografia serifada, tokens cor primaria e link acesso portal registrado sem valor extra passam e valor extra depois bloqueia, chave allen sextavada, tokens espacamento layout, tokens fonte titulo, link acesso sistema registrado, senha forte recomendada e url privada removida sem valor extra passam e valor extra depois bloqueia, chave catraca, chave soquete, chave de fenda cruzada, tokens margem pagina, tokens raio borda, tokens sombra cartao, tokens altura linha, tokens cor fundo, tokens fonte texto e link acesso portal publico sem valor extra passam e valor extra depois bloqueia, estado expirado, revogado, usado, antigo, removido e inativo sem valor passa e valor depois do estado bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta13.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'frase inofensiva de wake', escopo: 'gramatica de tokens inocentes provados em tipo inofensivo incluindo feriado nacional amanha, feriado municipal amanha, ponto facultativo amanha, ponto facultativo sexta, recesso amanha, folga coletiva amanha, equipe folga, ferias, treinamento, integracao, parametros periodo diario, decisao manter, decisao array manter, feriado prolongado amanha, aniversario cliente hoje, aniversario empresa hoje, ferias equipe janeiro, festa empresa sexta, nenhumas decisoes pendentes e nenhumas alteracoes hoje, nenhumas alteracoes recentes e festa junina empresa, token desconhecido ou grave acorda e titulo so com nenhum, nenhuma, nenhuns ou nenhumas acorda', dono: 'Kael', teste: 'tests/frente-b-volta13.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'metadado de wake e tracking na forma provada', escopo: 'id, data, hora, nome e enum curtos na forma provada, metadado nulo, vazio, objeto vazio, array de nulo, array de false, array de zero ou texto zero 00, 0.0 e 0,00, misto false, 0 e null em qualquer posicao e parametros diario com 0 ou false e array com nenhum, nenhumas ou nenhuns em qualquer chave acorda ou alerta, nenhumas com pontuacao acorda sem erro de segredo e titulo so com nenhum, nenhuma, nenhuns ou nenhumas acorda igual a decisao em array e decisao escalar com negacao generica, objeto ou array vazio em acao, decisao, metadados e parametros acorda, parametros periodo diario, decisao manter, decisao array manter e nenhumas alteracoes recentes provados dormem, nome generico so com qualificador positivo provado ou sobrenome como Cliente Almeida, Conta Corrente, Cliente Novo e Cliente Antigo, forma fora disso acorda ou alerta', dono: 'Kael', teste: 'tests/frente-b-volta13.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'sucesso provado de tracking', escopo: 'vocabulario de sucesso incluindo pago, autorizado, operante, rodando, acessivel e carregado, andamento provado em andamento, progresso, in progress, aguardando pagamento, aguardando retorno, aguardando retorno cliente, aguardando aprovacao cliente, aguardando aprovacao do cliente, aguardando aprovacao de cliente, em revisao pelo cliente, em analise pelo cliente, pending review, pending client review, pending customer approval, awaiting review, awaiting customer approval, under review, in review, in client review, client review pending, client review in progress, waiting, waiting for client, waiting on client, waiting for approval from client, aguardando feedback cliente, em aprovacao pelo cliente, client approval pending, waiting for customer approval, under client review, awaiting feedback client, aguardando feedback anunciante, em aprovacao anunciante, waiting advertiser approval, aguardando validacao cliente, em conferencia cliente, waiting customer confirmation, aguardando confirmacao cliente, aguardando feedback conta, em aprovacao empresa, aguardando feedback gestor, em aprovacao agencia, waiting agency approval, aguardando validacao responsavel, aguardando retorno suporte, pending agency review, awaiting platform approval, em analise plataforma, aguardando aprovacao meta, em andamento cliente, in progress client, em analise, revisao, agendado, programado, criado, gerado, iniciado, started, received, sent, successful, succeeded, passed, enabled, habilitado e scheduled, resolucao provada erro resolvido, falha corrigida, falha ja corrigida, foi corrigido, foi resolvido, foi consertado, foi reparado, foi solucionado, foi normalizado, ja foi corrigido, esta corrigido, resolvido hoje, tracking foi corrigido, bloqueio liberado, bloqueio ja liberado, problema resolvido, error resolved, error has been resolved, issue fixed e issue has been fixed, negacao composta de erro, resolvido em objeto e polaridade booleana provadas, negacao de resolucao como erro nao resolvido, metadado nulo ou vazio e parametros em array vazio alertam, estado desconhecido alerta, espera, objeto e ator estruturais com ator de papel, departamento ou plataforma como dono, owner, legal, compliance, tiktok, atendimento, comercial, financeiro, juridico, vendor, merchant, lojista, vendedor, comprador, operador, analista, engenharia, engineering, security, seguranca, marketing, midia, trafego e qa e objeto liberacao, aceite, homologacao, parecer, posicionamento, teste, testing, configuracao, instalacao, assinatura e cadastro nao alerta, ator desconhecido, erro ou bloqueio alerta', dono: 'Kael', teste: 'tests/frente-b-volta13.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'mime registrado com conteudo provado', escopo: 'so mime da allowlist registrada em adapters, csv e json so no conteudo proprio, ndjson e jsonl so em linhas JSON provadas, excel e text/plain com CSV ou JSON provado, xml e octet-stream so com CSV provado, inclusive CSV pipe, minimo data e gasto com cabecalho Day e Cost, Dia e Valor usado (BRL), Date e Amount spent (BRL), Dia e Valor usado (R$), Date e Cost in BRL, Data e Despesa, cabecalho com moeda Valor gasto (R$), Custo (R$), Cost (USD), Investimento (R$), Total cost (BRL) e Gasto total (R$), Investimento total com qualquer moeda ou sem moeda, Total investimento, Valor total gasto, Ad spend, Spend total, Total ad spend, Amount spent total, Gasto total anuncios, Valor gasto total, AdSpend, Gasto anuncios, Valor investido total, Media spend, Ad cost total, Total ad cost, Custo, Gasto e Investimento anuncios, Media, Advertising e Campaign spend e cost, Amount spent ads, Custo, Gasto e Investimento midia, Gasto campanha, Total gasto, Gasto geral e Valor total investido anuncios, Custo dos anuncios, Valor investido em anuncios, Despesas e Despesa anuncios, Valor gasto anuncios e Cost ads com gasto correto ou erro claro e nunca zero silencioso, valor invalido abc, N/A e null, objeto em campo numerico, metrica negativa, data inexistente, percentual em gasto, conversoes, ctr, cpc e alcance objeto, array ou negativo e data array ou ano 0000 e erro claro e nunca zero, campo numerico estrutural ctr_medio, alcance_unico, conversoes_unicas, total_conversions, conversion_rate, impressoes, cliques, leads e vendas_totais objeto, array, negativo ou abc e erro claro, gasto_centavos fracionario e gasto duplicado divergente e erro claro, custo ou valor investido por anuncio unitario nao e gasto total e da erro claro, cabecalho Despesas totais anuncios, Gasto, Investimento e Custo publicidade e Valor investido midia paga importa, data 17/12/2026, 17-12-2026 e 17.12.2026 importa, formato americano 1,234.56 importa 123456 centavos, Reporting starts e Amount spent, ou data e gasto_total, separador dois pontos na allowlist, ndjson com BOM aceito, conteudo ndjson em mime csv e erro claro, cabecalho repetido ou preambulo curto, mime fora da allowlist nao importa pelo conteudo, campo numerico estrutural receita_total, revenue_total, valor_conversao_total, ticket_medio, cliques_link, link_clicks, reach_unique, unique_reach, usuarios_unicos, sessoes e pedidos_totais objeto, array, negativo ou abc e erro claro, e receita duplicada divergente e erro claro com duplicada igual importando, campo numerico com cara de metrica receita_liquida, receita_bruta, faturamento_liquido, faturamento_bruto, revenue_net, revenue_gross, valor_conversao_liquido, usuarios_ativos, pedidos_pagos, vendas_liquidas, conversoes_pagas, alcance_organico, impressoes_organicas, leads_ativos e camelCase receitaTotal, ticketMedio, cliquesLink, usuariosUnicos, sessoesTotais, pedidosTotais, impressoesTotais e cliquesTotais com objeto, array, abc, null ou negativo e erro claro, receita valida em receita_liquida, receita_bruta, faturamento_liquido, receitaTotal e totalReceita mapeia, receita duplicada divergente em qualquer grafia conhecida para, conceito liquido, bruto e recorrente distinto da receita comum e conferido com prioridade registrada, centavos em qualquer posicao nao multiplica de novo e dinheiro sem mapeamento certo e erro explicito', dono: 'Kael', teste: 'tests/frente-b-volta13.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'forma interna de fila e autocriacao', escopo: 'tokens internos provados incluindo relatorio interno financeiro, relatorio da equipe, checklist tracking interno e resumo interno diario, schema estrito recursivo com campo extra aninhado rejeitado, tipos estritos e antes e depois so objeto estrito, campos registrados conferidos, aprovador obrigatorio e auditor com identidade registrada ou nome completo de sobrenome distinto sem raiz exata de Kael como Kaito Silva e Kaela Silva, forma ou ator fora da forma provada pede Thomas', dono: 'Thomas', teste: 'tests/frente-b-volta5.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'codigo de campanha, produto e rastreio em campo provado', escopo: 'campo exato codigo_campanha com ano, codigo_produto com forma de produto e codigo_rastreio com forma de rastreio, e frase codigo da campanha com ano, codigo do produto ou codigo de rastreio na forma provada, frase fator risco alto e codigo produto azul na forma de dominio provada, qualquer outro code, codigo, token, senha, password, passcode, autenticador, fator, verificacao, confirmacao, acesso temporario, chave de seguranca, palavra passe, frase secreta, verificador, validador, cupom, voucher, access key, security key, chave temporaria, chave unica, numero secreto, pass phrase, secret word, plural senhas, tokens, codigos, passwords, cupons, vouchers, palavras passe, frases secretas, chaves de seguranca, chave, chave mestra, descartavel, de entrada e de liberacao, palavra de entrada, frase de recuperacao, passkey, auth, acesso, credencial temporaria, backup codes, recovery key, public key, segredo, segredos, secrets, pins, OTPs, private keys, api keys, secret keys, access keys, master keys, recovery keys, session keys, api secrets, client secrets, recovery codes, palavra secreta, palavras secretas, segredo cliente, segredos cliente, signing keys, encryption keys, ssh keys, access codes, security codes, one time codes, dados login, credentials, jwt, cookie sessao, certificado privado, magic link, link magico, de recuperacao, de redefinicao, de convite e de ativacao, seed, recovery e mnemonic phrase, frase semente, palavras de recuperacao, login details, login info, informacoes e detalhes de login, private, signing e encryption certificate, service account, account, deploy, license, activation e shared key, id e identificador de sessao, cabecalho de autorizacao, dados bancarios e de cartao, wallet seed, backup phrase, link, url ou endereco com qualificador de acesso, recuperacao, redefinicao, convite, ativacao, temporario, unico, secreto, privado, magico, reset, sign-in, login, access, recovery, invitation, activation, one-time ou temporary em qualquer ordem, dados, informacoes, detalhes, details, info ou numero com conta, banco, cartao, pagamento, login ou sessao em qualquer ordem, recovery ou backup words, palavras backup, digital certificate, frase carteira, header autorizacao e identificador login com valor bloqueia, conector destinado a, destinado ao, referentes a, sobre, referente ao, pertinentes a, voltados para, direcionados para, com destino a, para fins de, concernente a, alusivo a, tocante a, visando, com finalidade de, para efeito de, em relacao a e for the purpose of, e classe estrutural de conector por radical de gerundio, participio e adjetivo de finalidade, entre cabeca singular ou plural e qualificador ou depois do par, valor antes do par, valor depois de enchimento de estado, colado linktemporario, urlprivada, dadospagamento, paymentdetails e recoverywords, uso unico e uso temporario, plural links e acessos com qualificador com valor bloqueia, link, url, endereco e acesso descartavel, efemero, provisorio, passageiro, perecivel, volatil, transitorio, momentaneo, fugaz, expiravel, de curta duracao, validade curta, validade limitada, expiring, short lived, time limited e limited time com valor bloqueia e estado sem valor passa, e campo api_keys, credenciais, autenticacao, autenticacoes, magic_link, link_magico, link_recuperacao, id_sessao, dados_bancarios, dados_cartao, frase_semente, dados_pagamento, numero_conta, account_details, linkTemporario, temporarioLink, urlPrivada, paymentDetails, detailsPayment, backupWord, carteiraFrase, urlOneTime, signInEndereco, enderecoSignIn, links_temporarios, urls_privadas, linkDescartavel, descartavelLink, urlDescartavel, linkEfemero, urlEfemera, linkProvisorio, urlProvisoria, linkPassageiro, urlPassageira, linkPerecivel, perecivelLink, urlVolatil, volatilUrl, linkTransitorio, urlTransitoria, linkMomentaneo, urlMomentanea, linkFugaz, linkExpiravel, urlExpiravel, expiringLink, linkExpiring, shortLivedLink, linkCurtaDuracao, urlValidadeCurta, linksPereciveis, link_perecivel, url_volatil, chavePrivada, tokenAcesso e senhaTemporaria com valor bloqueia, camelCase nao apaga inicial, salvo estado sem valor, cupom e voucher vencido, expirado, ativo ou de desconto provado, codigo de desconto ou promocional provado, ou frase benigna exata chave fenda, chave fenda numero2, chave fenda pequena, chave inglesa pequena, chave boca pequena, chave de boca pequena, chave catraca, chave soquete, chave de fenda cruzada, tokens tipografia, tokens espacamento, tokens margem pagina, tokens raio borda, tokens sombra cartao, tokens altura linha, tokens cor fundo, tokens fonte texto, link acesso portal publico, chave casa, acesso livre, acesso gratuito, acesso publico, tokens design, tokens cor, tokens cor azul, tokens design azul, codigo aberto e codigo fonte aberto sem valor extra, palavra sensivel com separador til, mais, ponto medio, virgula, dois pontos ou pipe entre letras e leet euro bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta13.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'campo numerico provado', escopo: 'sequencia de digitos com qualquer separador nao alfanumerico ou emoji e total de 8 ou mais bloqueia em texto livre, salvo valor numerico em campo numerico do dominio provado exato, campo inventado com centavos ou percentual no nome nao libera agrupado, e formas exatas de data, hora, dinheiro, percentual e milhar', dono: 'Kael', teste: 'tests/frente-b-volta5.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'campos provados do dominio', escopo: 'nomes exatos registrados no codigo em CAMPOS_PROVADOS, valor continua varrido e campo desconhecido com token bloqueia', dono: 'Kael', teste: 'tests/excecao-estreita.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'cabeca sensivel por posicao do valor volta 14', escopo: 'conector nao e porta, cabeca sensivel de pagamento, login, carteira, acesso, link, url, endereco e conceito bilingue equivalente com valor depois da cabeca, do qualificador ou do estado bloqueia nos 6 destinos, estado e qualificador sem valor passam, mencao sem valor nao vira falso positivo em massa', dono: 'Kael', teste: 'tests/frente-b-volta14.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'link com qualquer qualificador e campo composto volta 14', escopo: 'link, url, endereco ou acesso com qualquer qualificador e valor depois bloqueia sem depender de sinonimo de descartavel, qualificador com estado expirado e sem valor passa em qualquer cabeca, campo composto camelCase ou snake_case com cabeca de link e valor que nao e estado conhecido bloqueia, excecao publica estreita so valor em URL limpa provada', dono: 'Kael', teste: 'tests/frente-b-volta14.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'URL por escopo da rota volta 14', escopo: 'cabeca informativa com topico restrito depois e pagina publica de conteudo sem token de valor depois, cabeca comercial ou institucional com area ou documento em portugues ou ingles bloqueia, preco, plano, assinatura e cadastro publico de curso, evento, campanha, webinar, workshop, treinamento e mentoria passam sem token depois, rota publica comum desconhecida de conteudo passa sem token sensivel depois, token de valor depois de rota sensivel bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta14.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'coletor coluna extra preservada e receita por conceito volta 14', escopo: 'valor de compra, venda, pedido, transacao e conversao e receita por conceito em portugues e ingles e mapeia ou para por duplicada divergente, coluna extra numerica valida comum e preservada em metricas_extras relida sem derrubar a linha, campo numerico conhecido ou com cara de metrica com valor invalido erra explicito, receita operacional e financeira sao conceito distinto com prioridade registrada, receita por cliente preserva como extra e nao mapeia como total, percentual acima de 100 em roas e retorno e valido', dono: 'Kael', teste: 'tests/frente-b-volta14.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'wake normalizacao unica volta 14', escopo: 'mesma funcao de normalizacao e decisao para titulo, decisao escalar e decisao em array, negacao sozinha tem um resultado so nos tres campos, negacao com novidade, alteracao, mudanca e equivalente legitimo dorme nos tres, festa, recesso e evento comum de empresa dormem sem sinal grave', dono: 'Kael', teste: 'tests/frente-b-volta14.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'tracking forma de espera volta 14', escopo: 'espera, aprovacao, analise, revisao, teste e andamento com ator de papel, departamento, sistema ou plataforma, ou com objeto comum e cliente, nao alerta por estrutura, erro, bloqueio, falha, vencido, recusado, negado e equivalente grave alerta mesmo com ator conhecido, aguardando feedback banana continua alertando', dono: 'Kael', teste: 'tests/frente-b-volta14.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'chave ferramenta tokens design e acesso destino volta 14', escopo: 'chave com tipo de ferramenta e tokens com propriedade de design passam sem valor extra e bloqueiam com banana e abc123 depois, link acesso com destino publico ou operacional comum passa sem valor e bloqueia com valor, valor extra sempre bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta14.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'taxonomia conceito sensivel e complemento benigno volta 15', escopo: 'cabeca sensivel por radical bilingue de cobranca, checkout, faturamento, documento financeiro, saldo, credito, cofre e signin com valor depois bloqueia nos 6 destinos e em campo, complemento benigno por categoria de utilidade, documento civil, objeto, politica, controle, aplicativo, duracao, destino publico, ferramenta, design, temporario e expressao passa sem valor extra e bloqueia com banana e abc123 depois, estado sem valor passa e com valor bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta15.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'URL documento pagamento e cabeca informativa volta 15', escopo: 'documento de pagamento boleto, fatura, extrato, recibo, comprovante, invoice, receipt e statement em cabeca comercial bloqueia, cabeca informativa tutorial, wiki, documentacao, central de ajuda, manual, guia, faq, ajuda e suporte com topico passa sem token, assinatura e preco em qualquer ordem publica passa sem token, token depois de rota sensivel bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta15.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'coletor receita conceito, sessions e milhar brasileiro volta 15', escopo: 'receita por conceito de checkout, conversao total, pedido total, ecommerce e vendas total mapeia ou para por duplicada divergente, sessions e session_count sao metrica comum preservada como extra relida, contagem e dinheiro em texto com ponto de milhar brasileiro viram milhar, decimal com virgula e decimal com ponto em taxa continuam corretos', dono: 'Kael', teste: 'tests/frente-b-volta15.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'wake ausencia e evento social volta 15', escopo: 'negacao com pendente, mudanca, novidade, ocorrencia e equivalente de ausencia dorme em titulo, decisao escalar e decisao em array, evento social comum de equipe dorme sem grave, nenhum e nenhuma sozinhos acordam e nada e sem dormem nos tres campos', dono: 'Kael', teste: 'tests/frente-b-volta15.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'tracking ator coletivo, objeto operacional e ordem inglesa volta 15', escopo: 'ator coletivo e de governanca diretoria, comite, conselho, board e committee nao alerta em forma de espera, objeto operacional com pedido e cliente nao alerta, ordem inglesa espera objeto e ator nao alerta, grave junto alerta e aguardando feedback banana alerta', dono: 'Kael', teste: 'tests/frente-b-volta15.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'segredo legitimo destino, ferramenta, grid e interino volta 15', escopo: 'chave com objeto fisico comum e reserva, tokens com propriedade de layout e grid, link acesso e acesso com destino publico comum biblioteca e catalogo, qualificador temporario interino sem valor e com expirado e tokens expirado sem valor passam, valor banana e abc123 depois bloqueia em todos', dono: 'Kael', teste: 'tests/frente-b-volta15.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'registro conjuntos varredura codigo volta 15', escopo: 'varredura do codigo inteiro enumerando todo conjunto, lista, mapa e regra liberadora independente do nome em docs/REGISTRO-CONJUNTOS.json com escopo, dono, prova, teste, contagem e hash, conjunto que nao libera nada classificado com motivo, teste reprova conjunto novo sem registro, registro sem conjunto e contagem ou hash divergente', dono: 'Kael', teste: 'tests/frente-b-volta15.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'conceito sensivel categoria financeira autenticacao volta 16', escopo: 'instrumento de pagamento, transferencia e deposito, emprestimo e financiamento, folha e salario, saldo, certificado, nota fiscal, agencia, cheque, imposto, titulo de credito, saque, hipoteca, roteamento bancario e dinheiro em portugues e ingles com valor antes ou depois bloqueiam, estado sem valor passa e estado com valor bloqueia, chave privada, chave pix e authorization com valor antes ou depois bloqueiam', dono: 'Kael', teste: 'tests/frente-b-volta16.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'complemento benigno cabeca certa volta 16', escopo: 'destino local so libera link, url, endereco e acesso, utilidade so conta e cobranca, documento civil so carteira e certificado, design so tokens, ferramenta e movel so chave, sessao institucional so sessao, senha, token, saldo, cobranca e checkout com biblioteca bloqueiam, frase benigna completa com valor extra depois bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta16.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'mencao comum categoria volta 16', escopo: 'sessao plenaria e de fotos, banco de sangue, saldo devedor, comprovante de residencia, cartao pre pago, conta de esgoto, carteira de habilitacao, chave do armario, tokens font e grade e acesso estadio passam sem valor extra e bloqueiam com banana e abc123 depois', dono: 'Kael', teste: 'tests/frente-b-volta16.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'URL informativa conceito query publica volta 16', escopo: 'comunidade, forum, escola, curso, base de conhecimento, knowledge, tutorial, wiki, documentacao, central de ajuda, manual, guia, faq, ajuda e suporte com topico passam sem token, query plano, tema e topico comum passa sem token sensivel, carreiras e imprensa passam, comercial com documento e token depois de rota bloqueiam', dono: 'Kael', teste: 'tests/frente-b-volta16.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'coletor receita conceito numero formato volta 16', escopo: 'venda bruta e liquida, pagamento, valor pago, valor recebido, renda, ganhos, total de vendas, cesta e carrinho mapeiam receita ou param por duplicada divergente, nunca contagem, checkout_revenue e receita, initiate_checkout e funil preservado, zero antes do ponto e decimal, cpc e cpm preservam decimal, contagem fracionaria em texto e erro explicito', dono: 'Kael', teste: 'tests/frente-b-volta16.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'wake ausencia gramatica social volta 16', escopo: 'negacao ou zero com objeto de ausencia consta, incidente, movimento, mudanca, erro, falha, ocorrencia, novidade e pendencia dorme nos tres campos, lanche, happy hour, festa e recesso de equipe dormem sem grave, grave junto acorda nos tres', dono: 'Kael', teste: 'tests/frente-b-volta16.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'tracking ator coletivo objeto operacional volta 16', escopo: 'lideranca, shareholders e executives nao alertam em forma de espera, conferencia nota cliente, rota entrega cliente, despacho pedido e estoque produto nao alertam, grave junto alerta e aguardando feedback banana alerta', dono: 'Kael', teste: 'tests/frente-b-volta16.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'registro toda regra liberadora volta 16', escopo: 'varredura de src nas formas enumeradas conjunto, lista, mapa, objeto, objeto geral, regex, teste de regex, comparacao de texto, caso, includes, startsWith, endsWith, condicao com texto ou regex, ternario e funcao, com classificacao, escopo com linha, dono por area, prova por tipo, teste, contagem e hash, derivado que decide liberacao e liberador derivado', dono: 'Kael', teste: 'tests/frente-b-volta16.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'categoria financeira e identidade completa volta 17', escopo: 'folha, beneficio, pensao, holerite, contracheque, payslip, reembolso, refund, cashback, fgts, inss, previdencia, comissao, juros, multa, dividendo, indenizacao, conta corrente, documento de identidade, cnh, titulo de eleitor, biometria e puk em portugues e ingles com valor antes ou depois bloqueiam, campo texto e numerico de instrumento forte bloqueia, estado sem valor passa e estado com valor bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta17.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'complemento benigno nunca libera cabeca forte volta 17', escopo: 'politica, aplicativo, qualificador publico e verbo comum nunca liberam senha, token, cvv, iban, pix, saldo, cobranca, checkout, authorization, loan, balance e chave privada, complemento benigno so libera cabeca fraca e mencao comum provada por par, frase benigna completa com valor extra depois bloqueia sempre, nota, titulo, plano e documento comum incluidos', dono: 'Kael', teste: 'tests/frente-b-volta17.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'mencao comum e cabeca curta volta 17', escopo: 'banco de areia, endereco de local publico, plano de voo, nota de aula, titulo de livro e documento comum passam sem valor e bloqueiam com valor, cabeca curta tax, doc, bic e ted so casa como token ou segmento provado, nunca prefixo de palavra comum longa como taxonomia, documentacao, bicicletario, documentario e tedioso', dono: 'Kael', teste: 'tests/frente-b-volta17.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'URL documento area e informativa volta 17', escopo: 'documento financeiro por conceito reembolso, fatura, boleto, extrato, recibo, comprovante, invoice, receipt, statement e refund em cabeca comercial bloqueia, area privada por conceito area restrita, area do cliente, minha conta, painel, dashboard, portal e private bloqueia mesmo depois de ajuda, cabeca informativa biblioteca, universidade, treinamentos, helpcenter, centro de ajuda e base de conhecimento com conector e forma colada com topico passa sem token, topico publico investidores e sustentabilidade passa, query de assunto com topico financeiro comum passa sem token e query com senha, pix e token bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta17.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'coletor receita contagem custo por conceito volta 17', escopo: 'receita por conceito de valor faturado, quantia recebida, valor liquidado, creditado e arrecadado, arrecadacao, total vendido, renda operacional, valor de conversao onsite e offsite, receita estimada, parceiro, publisher, anuncio e YouTube mapeia ou para por duplicada divergente, centavos de receita total mapeia sem multiplicar, contagem com conector total, numero e quantidade de vendas, pedidos e compras e realizados mapeia sem virar receita, custo de midia, investimento publicitario, aquisicao total, valor aplicado e aplicacao total mapeia gasto, dinheiro e contagem conhecidos nao somem como extra', dono: 'Kael', teste: 'tests/frente-b-volta17.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'wake ausencia participio ingles volta 17', escopo: 'gramatica de ausencia com objeto intercorrencia, anormalidade, irregularidade, divergencia, inconsistencia, anomalia e issues, participio detectados, encontrados, found e reported e ingles nothing to report dorme em titulo, decisao escalar e array, grave junto acorda nos tres, nenhum e nenhuma sozinhos acordam como custo aceito', dono: 'Kael', teste: 'tests/frente-b-volta17.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'tracking papel objeto bilingue volta 17', escopo: 'objeto operacional certificado, mercadoria, insumo, material e carga com cliente ou forma de operacao nao alerta, papel bilingue accountant, consultoria, consultant e carrier nao alerta em espera, analise e coleta, grave junto alerta e nonsense banana alerta', dono: 'Kael', teste: 'tests/frente-b-volta17.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'registro regra efetiva runtime volta 17', escopo: 'varredura de src nas formas enumeradas incluindo conjunto e mapa de runtime preenchidos depois, condicao numerica que decide, regex dinamica com padrao ou montagem, Object.fromEntries, indexOf, match, has, get, comparacao indireta concatenada, atribuicao em indice e funcao ou metodo inteiro de classe e objeto com contexto proprio, quem decide liberacao, bloqueio, dedup, silencio, duplicada e importacao e liberador ou derivado, nunca nao liberador de runtime escondido', dono: 'Kael', teste: 'tests/frente-b-volta17.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'identidade e financas categoria completa volta 18', escopo: 'documento trabalhista e social ctps, pis, pasep, nis, nit e sus, identidade ssn, social security, driver license, data de nascimento, date of birth, prontuario, medical record e carteirinha, e financas honorarios, irpf, darf, declaracao de imposto, overdraft, linha digitavel e nosso numero em portugues e ingles com valor antes ou depois bloqueiam nos 6 destinos, campo texto e numerico de identidade forte bloqueia, estado sem valor passa e estado com valor bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta18.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'complemento de conteudo nunca libera cabeca forte volta 18', escopo: 'manual, tutorial, guia, artigo, politica, aplicativo, publico e verbo comum nunca liberam senha, token, cvv, saldo, loan, pix, iban e chave privada em ordem cabeca mais complemento, so forma de topico provada manual de senha, guia de pix, tutorial de token, artigo sobre saldo artefato de cabeca sensivel e sobre cabeca sensivel passa sem valor extra e bloqueia com valor, evento, servico, coletivo e cabeca desconhecida de cabeca sensivel bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta18.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'mencao comum periodo estado pago e processo volta 18', escopo: 'balanceamento de carga, tokenizacao de cartao, contracheque mensal, holerite mensal, pensao mensal, folha de pagamento mensal, conta corrente empresarial, comissao paga, juros altos e dividendo pago passam sem valor extra e bloqueiam com banana e abc123 depois, periodo, estado pago e qualificador empresarial so liberam mencao financeira comum, nunca cabeca forte de credencial', dono: 'Kael', teste: 'tests/frente-b-volta18.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'URL area privada token depois de topico fragmento volta 18', escopo: 'area privada por conceito minha area, area logada, conta e perfil depois de ajuda, configuracoes, settings, backoffice, intranet, console e workspace bloqueia mesmo depois de ajuda, token depois de topico bloqueia sempre palavra comum e codigo em qualquer cabeca, fragmento com cabeca sensivel, documento financeiro e senha bloqueia e fragmento publico comum passa, cabeca informativa faculdade, helpdesk, baseconhecimento colada e capacitacao e forma como pagar e como emitir com documento passa sem token, query q com topico financeiro comum passa sem token sensivel', dono: 'Kael', teste: 'tests/frente-b-volta18.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'coletor unidade micros e conceito plataforma volta 18', escopo: 'custo por unidade micros cost_micros e spend_micros mapeia gasto dividindo por um milhao com duplicada divergente parando, verba, orcamento, budget, amount, valor, investimento, gasto e custo com qualificador gasto, investido, utilizado, realizado, spent e used mapeia gasto, sales quantity mapeia vendas, cross device e view through conversion value mapeia receita ou para por duplicada, coluna comum de plataforma nao erra como desconhecida nem some em extra', dono: 'Kael', teste: 'tests/frente-b-volta18.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'wake ausencia inglesa gramatica volta 18', escopo: 'nothing com adjetivo de ausencia, all clear, no com objeto de ausencia updates, alerts, discrepancies, pending items e participio recorded e found dorme em titulo, decisao escalar e array, grave junto continua acordando, nenhum e nenhuma sozinhos acordam como custo aceito', dono: 'Kael', teste: 'tests/frente-b-volta18.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'tracking papel objeto bilingue volta 18', escopo: 'papel e objeto bilingue courier, bookkeeper, warehouse, motoboy, remessa e coleta nao alerta em espera, despacho, estoque e pickup, grave junto e nonsense banana continuam alertando', dono: 'Kael', teste: 'tests/frente-b-volta18.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'registro decisao por efeito volta 18', escopo: 'varredura de src por efeito de decisao incluindo operador in, Object.hasOwn, hasOwnProperty, Reflect, getter, async, WeakSet e WeakMap quando decidem, funcao que decide liberacao, bloqueio, identidade, dedup, silencio, duplicada, importacao e normalizacao que alimenta decisao e liberador, derivado ou regra nunca nao liberador escondido, delegacao que so repassa para regra registrada e derivado com destino nomeado, contexto de getter, async, metodo de classe e objeto e proprio', dono: 'Kael', teste: 'tests/frente-b-volta18.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'documento identificador categoria ampla volta 19', escopo: 'veiculo renavam, placa, chassi e crlv, registro inscricao estadual e municipal, alvara de funcionamento, ein, voter id, medicare, imei, serial number, numero de serie, matricula do funcionario, laudo, receita e diagnostico medico, das do mei, seguro de vida e apolice em portugues e ingles com valor antes, depois ou com conector bloqueiam nos 6 destinos, campo texto e numerico de identificador forte bloqueia, estado sem valor passa e estado com valor bloqueia, score de credito, chave da nota fiscal e codigo de barras do boleto expirado sem valor passam', dono: 'Kael', teste: 'tests/frente-b-volta19.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'complemento conteudo nunca libera ordem direta volta 19', escopo: 'mentoria, checklist, roteiro, resumo, tutorial, manual, guia, artigo, podcast, palestra, treinamento, workshop, curso, aula, live, seminario, conferencia, webinar, video, livro, apostila, imersao, bootcamp, masterclass, planilha, template, entrevista, documentario e ebook nunca liberam cabeca sensivel forte ou fraca em ordem direta, artefato de cabeca sensivel e sobre cabeca sensivel passa sem valor e bloqueia com valor, evento, servico, coletivo, curso, oficina, palestra, treinamento, comunidade, clube e aulao de cabeca sensivel bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta19.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'URL area privada dado pessoal fragmento volta 19', escopo: 'area privada por conceito de dado pessoal e administracao meus dados, dados pessoais, administracao, financeiro como area, conta, perfil e configuracoes em caminho e fragmento bloqueia depois de qualquer cabeca, fragmento publico comum passa, cabeca publica portal e eventos com documento como tema passa sem token, segunda via de documento e como abrir conta como topico publico passa sem token e token depois bloqueia', dono: 'Kael', teste: 'tests/frente-b-volta19.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'coletor conceito unidade contagem volta 19', escopo: 'gasto por conceito orcamento executado e consumido, budget consumed e executed, amount invested, applied e spent micros mapeia gasto com unidade certa, contagem quantity sold, units sold, conversions quantity, leads quantity e qtd vendas mapeia vendas, conversoes ou leads sem virar receita e sem sumir em extra, total sales e regra registrada de receita valor e contagem exige count, quantity, qtd, units ou sold, duplicada divergente para', dono: 'Kael', teste: 'tests/frente-b-volta19.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'wake normalidade inglesa gramatica volta 19', escopo: 'gramatica de normalidade inglesa all com normal, clear e quiet, all systems normal, everything ok e fine, no action needed e required e no updates available dorme em titulo, decisao escalar e array, grave junto continua acordando, nenhum e nenhuma sozinhos acordam como custo aceito', dono: 'Kael', teste: 'tests/frente-b-volta19.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'tracking operacao logistica conceito volta 19', escopo: 'operacao logistica por conceito shipment, expedicao, caixa, pallet, volume, postman, entregador, despacho, estoque e coleta nao alerta em espera e operacao com cliente, grave junto e nonsense continuam alertando', dono: 'Kael', teste: 'tests/frente-b-volta19.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'registro funcao efeito retorno volta 19', escopo: 'registro de funcao por efeito de retorno funcao expressao, arrow, declaracao, metodo, getter, setter, async, gerador e privado com retorno de comparacao, Array.isArray, Number.isInteger, includes.call, hasOwn, in, Reflect e qualquer chamada de decisao e liberador, derivado ou regra com contexto proprio, nunca ausente, topo solto ou nao liberador, funcao pura sem decisao continua nao liberador com prova, documento afirma so escopo provado de src nas formas enumeradas', dono: 'Kael', teste: 'tests/frente-b-volta19.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'cabeca curta palavra comum balanceamento volta 19', escopo: 'cabeca curta so casa token ou segmento provado, nunca prefixo de palavra comum longa nova como suspensao do carro, piscinao do clube e nitroglicerina proibida, balanceamento contabil como processo passa sem valor e bloqueia com valor', dono: 'Kael', teste: 'tests/frente-b-volta19.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'identificador conceito forma volta 20', escopo: 'identificador por conceito e forma id e number com qualificador institucional, numero e registro de objeto institucional, valor antes depois e com conector, campo texto e numerico bloqueiam, estado expirado e vencido sem valor passa e com valor bloqueia, sem persistir nos seis destinos', dono: 'Kael', teste: 'tests/frente-b-volta20.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'complemento conteudo topico processo volta 20', escopo: 'complemento de conteudo ou servico nunca libera cabeca sensivel em ordem direta nem com genitivo forte, artefato de cabeca sensivel e sobre cabeca sensivel passa sem valor e bloqueia com valor, evento, servico e coletivo de cabeca sensivel bloqueia, processo comum balanceamento de pneus passa sem valor e bloqueia com valor', dono: 'Kael', teste: 'tests/frente-b-volta20.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'URL area financeira pessoal topico documento volta 20', escopo: 'area privada por conceito financeiro e pessoal billing, faturamento, carteira, wallet, saldo, lista plural de pagamento e documento, dados bancarios e privacidade com dados depois de qualquer cabeca bloqueia, token depois de topico de documento e de frase segunda via e como verbo bloqueia, tema publico certidao, edital, documentos necessarios e segunda via conta luz passa sem token, fragmento publico comum passa', dono: 'Kael', teste: 'tests/frente-b-volta20.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'coletor unidade duplicidade conceito volta 20', escopo: 'unidade micros, cents e centavos mapeia gasto e receita por sufixo sem extra, gasto charged, expenditure, outlay, disbursement e desembolsado mapeia por conceito, total com conceito de contagem mapeia contagem, duplicada divergente em qualquer metrica para com erro e nunca sobrescreve em silencio', dono: 'Kael', teste: 'tests/frente-b-volta20.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'registro forma nova efeito volta 20', escopo: 'bind, call e apply com destino nomeado, metodo computado com contexto proprio sem topo solto, desestruturacao de array e objeto e ternario de funcoes com nome proprio e contexto unico, funcao retornada por fabrica com entrada propria, delegacao nomeando destino, funcao pura continua nao liberador com prova, contagem alegada igual a medida e registro regenerado igual ao codigo', dono: 'Kael', teste: 'tests/frente-b-volta20.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'wake normalidade gramatica volta 20', escopo: 'gramatica de normalidade completa em portugues e ingles status, healthy, sob controle, nenhuma acao necessaria, funcionando normalmente, business as usual e all services healthy dorme em titulo, decisao escalar e array, grave junto acorda, nenhum e nenhuma sozinhos acordam como custo aceito', dono: 'Kael', teste: 'tests/frente-b-volta20.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'tracking operacao logistica completa volta 20', escopo: 'operacao logistica completa saiu para entrega, coleta programada, etiqueta, armazem, conferente, expeditor, embalagem, pending label printing e out for delivery nao alerta, nonsense e grave continuam alertando', dono: 'Kael', teste: 'tests/frente-b-volta20.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'autocriacao script barato guardiao volta 20', escopo: 'erro real de identificador persistindo nos destinos vira causa classificada, script barato interno em rascunho reprova meia boca, aprova caso bom, wake dorme no comum e acorda so no importante com deduplicacao, lote e silencio, auditor diferente confere, promocao so com prova gravada e relida, regressao e rollback, parcial nunca vira pronto e guardiao reprova parcial como completo', dono: 'Kael', teste: 'tests/frente-b-volta20.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'identificador genitivo URL coletor registro autocriacao wake tracking volta 21', escopo: 'identificador de instalacao medidor inquilino tomador cadastro imobiliario guia recolhimento escritura plano saude licenciamento valor antes depois conector campo texto numerico estado sem valor passa com valor bloqueia sem persistir seis destinos, genitivo forte servico escola academia laboratorio clinica consultoria assessoria mentoria coaching nunca libera e topico comum processo seletivo extrato tomate saldo gols pix loja passa sem valor, URL configuracoes privacidade area privada token depois titulo eleitor matricula escolar credenciamento bloqueia excecao faq billing exata sem billings billing2 tema publico sem token passa, coletor duplicidade total orders orders count gross revenue conceito proceeds click count signups sales micros unidade milli micro cent centavo in cents in micros earnings cents total sales regra contagem, registro indice chave logico ou atribuicao separada callback contexto desestruturacao aninhada chave dinamica Symbol Proxy switch contexto unico delegacao destino funcao pura nao liberador, autocriacao promocao so script executavel executado gravado relido regressao sandbox guardiao executavel reprovacao acorda rollback, wake normalidade operational dia tranquilo dentro esperado as expected within normal range tudo certo grave junto acorda sem segredo, tracking operacao logistica centro distribuicao reagendada coleta reversa depot caminhao romaneio paletizada forklift nao alerta nonsense grave alerta', dono: 'Kael', teste: 'tests/frente-b-volta21.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'identificador genitivo URL coletor registro autocriacao wake tracking volta 22', escopo: 'identificador pessoa documento conta guia ficha credencial assinante valor antes depois conector estado junto campo texto numerico bloqueia sem persistir seis destinos estado puro objeto metrico comum passa, genitivo forte artefato e sobre cabeca sensivel passa sem valor evento servico coletivo desconhecido bloqueia comum estabelecimento processo metafora plano alimento esporte passa sem valor bloqueia com valor, URL token depois topico identificador fragmento privado bloqueia excecao faq billing exata sem prefixo sufixo hifen tema publico sem token passa, coletor dinheiro contagem conceito unidade mapeia ou erro claro singular total valor plural total contagem duplicidade qualquer metrica sem copiar extra, autocriacao script causa real casos causa trivial sem relacao reprova promocao reexecuta script guardiao hash conteudo executado sandbox forjado evidencia vazia print nao imagem reprova reprovacao acorda caso bom dorme rollback revoga, registro optional chaining spread defineProperty operador virgula atribuicao logica composta module exports contexto proprio unico delegacao destino funcao pura nao liberador contagem igual JSON, wake normalidade ausencia gramatica tres campos grave junto acorda sem excecao segredo, tracking operacao logistica destinatario filial temporal participio label shipment doca livre nao alerta nonsense grave alerta', dono: 'Kael', teste: 'tests/frente-b-volta22.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'identificador genitivo URL coletor registro autocriacao wake tracking volta 23', escopo: 'identificador pessoa papel documento desconhecido com valor ou token depois bloqueia texto campo texto numerico estrutura numerica antes depois campo extra wake e URL sem persistir seis destinos objeto comum provado e estado puro passam, genitivo coletivo evento servico desconhecido de cabeca sensivel bloqueia sem valor comum estabelecimento alimento plano metafora e artefato passam sem valor bloqueiam com valor, coletor saldo limite contagem nova e alias taxa custo mapeiam canonico ou erro claro duplicidade leads signups ctr cpc e vizinhos para metrica mapeada nunca copia extra dinheiro nunca extra silencioso, autocriacao promocao confere detectorCausa em casos independentes script mentiroso reprova esperado invertido reprova reprovacao depois promovido revoga na hora e acorda causa fora categorias com casos causa real print imagem estrutura real evidencia relacao entrega lugar exemplo reprova, registro ternario cadeia padrao desestruturacao campo classe Reflect set gerador getter IIFE async contexto proprio unico decisor retorno yield seta nunca nao liberador contagem igual JSON, wake normalidade ausencia gramatica tres campos grave junto acorda campo extra identificador nao expoe valor, tracking extravio e vizinhos graves alertam operacao ingles comum nao alerta nonsense grave alerta, suite serial rapida varredura registro e falso positivo otimizados sem afrouxar trava', dono: 'Kael', teste: 'tests/frente-b-volta23.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'identificador coletor autocriacao guardiao wake tracking registro volta 25', escopo: 'papel e documento juridico desconhecido com valor antes e depois bloqueia por morfologia e posicao texto campo estrutura wake URL sem persistir seis destinos genitivo coletivo de cabeca sensivel bloqueia sem valor objeto comum novo estado puro genitivo comum campo codigo objeto e URL horario onibus passam, coletor imposto tax nunca receita pagamento sem direcao erro claro dinheiro desconhecido saldo limite alias canoniza ou erro claro nomeando campo campo plausivel dinheiro nunca erro segredo duplicidade contagem metrica mapeada nunca extra reembolso taxa comissao bonus cashback payout saque deposito nunca receita, wake normalidade nova dorme tres campos grave junto acorda nunca erro segredo campo extra comum passa sensivel bloqueia sem expor, tracking operacao ingles portugues negacao resolucao nao alerta grave dano violacao contaminacao incendio roubo perda extravio alerta mesmo junto operacao, autocriacao caso independente fora molde template memorizador sempre bloqueia trivial reprovam causa vazia objeto generico relacao generica sem objeto concreto reprova mesmo Thomas causa legitima objeto concreto promove e propoe revogacao pos promocao acorda prova relida valor redigido, guardiao stuffing reprova relacao provada referencia lista auditoria entrega identidade completa exclusividade papel subsequencia ligada WebP lixo reprova JPEG real aprova PNG symlink hardlink copia parcial chamada padrao reprovam, registro WeakMap get gerador yield defineProperty exports spread array indice decisor valor padrao parametro nunca nao liberador contexto unico provado por tipo contagem igual JSON documentos', dono: 'Kael', teste: 'tests/frente-b-volta25.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
  { nome: 'identificador coletor autocriacao guardiao wake tracking registro volta 24', escopo: 'valor antes de papel ou documento desconhecido bloqueia por estrutura em texto campo estrutura aninhada antes depois wake e URL sem persistir seis destinos objeto comum por categoria ampla transporte instrumento utensilio eletronico movel vestuario ferramenta esporte e estado morfologico de papel passam, coletor reembolso taxa comissao bonus cashback payout saque deposito e vizinhos nunca receita canonico proprio com sinal duplicidade pelo conceito saldo limite contagem alias mapeiam ou erro claro nunca cru extra nem erro segredo saldo plausivel duplicidade sessions session_count ctr ctr_percent para, autocriacao casos independentes gerados fora do alcance do script memorizador reprova causa sem conteudo real reprova promocao reprovacao revoga e acorda trivial reprova caso bom dorme valor redigido, guardiao evidencia distinta por papel relacao provada alem palavra chave mesmo arquivo tres papeis reprova print decodificavel IDAT zlib valido relacao entrega keyword stuffing reprova, wake normalidade gramatica tres campos grave junto acorda nunca erro segredo campo extra sem expor valor, tracking operacao ingles comum e negacao ou resolucao de grave nao alerta grave novo alerta, registro bracket Map retorno funcao exports swap array Set contexto proprio unico codigo real decisor nunca nao liberador contagem igual JSON', dono: 'Kael', teste: 'tests/frente-b-volta24.test.js', registro: 'docs/EXCECOES-PROVADAS.md' },
];

// Registro de constantes e regras liberadoras, volta 14: toda
// constante liberadora do codigo, em segredo, URL, coletor,
// wake, tracking, fila e autocriacao, esta enumerada aqui e em
// docs/EXCECOES-PROVADAS.md. Teste da volta 14 varre src e
// reprova constante liberadora fora do registro e registro sem
// constante no codigo.
const CONSTANTES_LIBERADORAS_REGISTRADAS = [
  'ALFANUMERICO_VOCABULARIO_PROVADO', 'APELIDOS_KAEL', 'CABECAS_EVENTO_URL', 'CABECAS_INFORMATIVAS_URL', 'CABECAS_TAXONOMIA_SENSIVEL', 'COMPLEMENTO_BENIGNO_TOKENS',
  'COMPLEMENTOS_BENIGNOS_CATEGORIA', 'COMPLEMENTO_CATEGORIA_POR_TOKEN',
  'CABECAS_FORTES_URL', 'FUNCOES_LEITURA', 'DONO_POR_ARQUIVO', 'TOKENS_CAMPO_METRICA_NUMERICA',
  'CABECAS_METRICA_NUMERICA', 'CAMPOS_BOOLEANOS_TRACKING', 'CAMPOS_ID_PROVADO', 'CAMPOS_METADADO_TRACKING',
  'CAMPOS_METADADO_WAKE', 'CAMPOS_NEGATIVOS_TRACKING', 'CAMPOS_NOME_SLUG', 'CAMPOS_NUMERICOS_PROVADOS',
  'CAMPOS_ORIGEM', 'CAMPOS_POSITIVOS_TRACKING', 'CAMPOS_PROVADOS', 'CAMPOS_SEVERIDADE_WAKE',
  'CAMPOS_TEXTO_WAKE', 'CAMPOS_URL_PROVADA', 'CAMPOS_UTM_SLUG', 'CHAVES_EMAIL_PROVADO',
  'COLUNAS_CSV_CONHECIDAS', 'COLUNAS_GASTO', 'CONCEITOS_AREA_URL', 'CONCEITOS_TOPICO_URL',
  'CONTEUDOS_POR_FORMATO', 'ESTADO_ROTA_SENSIVEL', 'EXCECOES_PROVADAS', 'FORMATOS_IMPORTACAO_REGISTRADOS',
  'GRUPOS_ESTRUTURAIS_SEGREDO', 'IDENTIDADES_AUDITOR_REGISTRADAS', 'PADROES_SEGREDO_TEXTO', 'PALAVRAS_COM_NUMERO_PROVADAS',
  'PARAMETROS_QUERY_PROVADOS', 'PLATAFORMAS', 'RADICAIS_GRAVES_TRACKING', 'RADICAIS_SUCESSO_TRACKING',
  'RADICAIS_WAKE_GRAVES', 'RADICAIS_WAKE_INOCENTES', 'RAIZES_SENSIVEIS_QUEBRA', 'ROTAS_PUBLICAS_EXATAS',
  'RADICAIS_TAXONOMIA_SENSIVEL', 'SEGMENTOS_CAMINHO_SENSIVEL', 'SEGMENTOS_ROTA_RESTRITA',
  'TAXONOMIA_CONCEITO_SENSIVEL', 'TIPOS_WAKE_INOFENSIVOS', 'TOKENS_CAUSA_AUTOCRIACAO',
  'TOKENS_GRAVES_TRACKING', 'TOKENS_PECA_AUTOCRIACAO', 'TOKENS_PROVA_AUTOCRIACAO', 'TOKENS_WAKE_GRAVES',
  'TOKENS_WAKE_INOCENTES', 'CABECAS_IDENTIFICADOR_VOLTA20', 'QUALIFICADORES_IDENTIFICADOR_VOLTA20', 'PADROES_IDENTIFICADOR_VOLTA20', 'ESTADO_VOLTA20', 'CONECTORES_VOLTA20', 'OBJETO_METRICO_VOLTA20', 'CONTEUDO_SERVICO_VOLTA20', 'VOCABULARIO_ESTRUTURAL_COLADO', 'VOCABULARIO_ROTA_PUBLICA', 'VOCABULARIO_SUCESSO_TRACKING',
  'VOCABULARIO_URL_PROVADO', 'PAPEL_IDENTIFICADOR22', 'DOCUMENTO_IDENTIFICADOR22', 'CONTA_IDENTIFICADOR22', 'ESTADO22', 'QUALIFICADOR22', 'CONECTOR22', 'PAPEL_PESSOA23', 'PAPEL_EXTRA23', 'DOCUMENTO23', 'OBJETO_COMUM23', 'ESTABELECIMENTO23', 'ALIMENTO23', 'PLANO_COMUM23', 'TOPICO_COMUM23', 'COLETIVO23', 'ARTEFATO23', 'SENSIVEL_GENITIVO23', 'QUALIFICADOR_COMUM23', 'OBJETO_CATEGORIA24', 'OBJETO_COMUM25', 'PAPEL_JURIDICO25', 'DOCUMENTO_JURIDICO25', 'CACHE_TEXTO_SEGREDO23', 'ancoraPublica', 'andamentoEstrutural', 'antesPermitido',
  'atorExtraAndamento', 'benignoCodigo', 'benignoCredencial', 'benignoExtra',
  'cabecasSensiveis', 'clienteAndamento', 'colunaReceitaEstrutural', 'colunaReceitaPorUnidade',
  'colunasConhecidas', 'comum', 'conectorAndamento', 'conectorEstrutural',
  'conectores', 'conteudosPermitidos', 'corOuTamanhoBenigno', 'decisoesProvadas',
  'designTokens', 'dominio', 'ehAtorAndamento', 'ehBenigno',
  'ehBenignoCodigo', 'ehBenignoCredencial', 'ehObjetoAndamento', 'enchimentoEstado',
  'esperaAndamento', 'excecaoChaveLinkLimpo', 'excecaoChaveObjetoLink', 'excecaoLinkLimpo',
  'excecaoObjetoLink', 'fraseDecisaoProvada', 'frasesBenignas', 'graveAndamento',
  'grupos', 'ligacao', 'objetoAndamento', 'objetoExtraAndamento',
  'palavraComum', 'parametrosProvados', 'permitido', 'permitidoReceita',
  'qualificadorProvado', 'qualificadoresCanonicos', 'restoPermitido', 'sequenciasPublicasProvadas',
  'tipoProvado', 'tipoProvadoCodigo', 'vocabulario',
];

// Campo estruturado conhecido do dominio. Campo fora desta lista com
// valor em forma de token bloqueia, mesmo com nome novo e inocente.
const CAMPOS_PROVADOS = new Set((
  'id tipo titulo detalhe detalhes mensagem texto resumo observacao observacoes descricao conteudo assunto nota notas comentario recado body message summary note notes description content categoria subtipo acao motivo razao alerta aviso notificacao status situacao estado resultado evento cliente conta campanha plataforma canal publico risco valorcentavos criadoem decididopor decididoem motivodecisao decisao dono aprovacaoid numeroantes numerodepois causa ocorrencias pecaproposta antes depois teste auditoria aprovacao aprovadopor auditor aprovado passou prova criador atualizadoem sandbox mexedinheiro mexecliente mexepromessa data dia date gasto gastocentavos impressoes cliques leads conversas conversasqualificadas vendas receita receitacentavos frequencia comentariosnegativos fonte source conjunto anuncio palavrachave keyword keywords campanharef account accountid campaign campaignname campaignid adset adgroup grupo ad adname criativo platform cost spend valorgasto revenue valorconversao impressions clicks conversoeslead conversasiniciadas messages qualificados qualified sales compras purchases frequency negativecomments nome eventname name eventid eventoid utmsource utmmedium utmcampaign utmterm utmcontent gclid gbraid wbraid fbclid ctwaclid ttclid msclkid twclid lifatid epik sccid yclid rbclid dclid origem referrer referer clickid url pagina landingpage telefone whatsapp email empresa cnpj tetodiariocentavos tetoperiodocentavos saldocentavos saldominimocentavos gastosemconversaocentavos cpamaximocentavos contarestrita eventosobrigatorios cpaalvocentavos cplalvocentavos crmconfirmado gastominimocentavos ticketcentavos margempercentual retencaomeses taxafechamentopercentual taxaqualificacaopercentual percentualltgpparacac orcamentotestecentavos inicio fim leitura proximopasso fontes metricas configgasto configtracking configdecisao configfadiga configpagina contextorelatorio configwake estadowake agora historicoproblemas configautocriacao google meta youtube native fixture arquivo formato somenteleitura ctrpercentual cpccentavos cplcentavos custoporqualificadocentavos cpacentavos roas severidade severity nivel level prioridade priority urgencia urgency criticidade importancia importance grau sev exigedecisao idsvistos limiteporlote tiposimportantes maxidsvistos minimoocorrencias regiao cidade uf pais dispositivo navegador idioma valor value moeda currency preco quantidade timestamp hora consentimento duracao duracaoms tempo latencia tamanho peso contaref parametros params query utm atribuicao metodo versao ambiente meio indice contexto severidadealertas alertasgasto impressoesvistas anuncio_ref anuncioref conjuntoref contaref cliente produto modelo aparelho modeloaparelho parametros params query utm atribuicao contentname contentcategory contenttype categoria marca sku itemname productname devicemodel estorno estornode estornoconfirmado referenciaestorno vinculadoa premissasinvalidas premissasvalidas gastobrutocentavos gastoconsideradocentavos estornoprovadocentavos gastonegativosemprovacentavos codigocampanha campanhacodigo campaigncode codigoproduto produtocodigo productcode codigorastreio rastreiocodigo trackingcode codigopostal postalcode codigohttp httpcode statuscode codigoresposta responsecode day cost gastototal valorusado valorusadobrl investimentototal totalinvestimento valortotalgasto adspend spendtotal totaladspend amountspenttotal totalamountspent investimento gastototalanuncios gastoanuncios valorgastototal valorinvestidototal mediaspend totalmediaspend adcosttotal totaladcost adcost custoanuncios investimentoanuncios mediacost advertisingspend advertisingcost campaignspend campaigncost amountspentads customidia gastomidia investimentomidia gastocampanha gastogeral valortotalinvestidoanuncios'
).split(' '));

// Excecao estreita por campo, 18/12/2026: campo de nome e identificador
// nao aceita qualquer slug com digito. Cada categoria so aceita a forma
// provada dela, e segredo em campanha, cliente, conta, data, plataforma
// ou origem bloqueia igual a texto livre. Forma fora da provada bloqueia.
const CAMPOS_NOME_SLUG = new Set((
  'campanha campaign campaignname conta account contaref cliente empresa nome name eventname conjunto conjuntoref anuncio anuncioref adname criativo grupo adset adgroup palavrachave keyword keywords campanharef campaignid accountid origem source plataforma platform regiao cidade uf pais dispositivo navegador idioma fonte canal meio metodo ambiente decisao risco dono auditor criador aprovadopor decididopor produto modelo aparelho modeloaparelho categoria marca itemname productname devicemodel'
).split(' '));
const CAMPOS_ID_PROVADO = new Set((
  'id eventid eventoid aprovacaoid idsvistos'
).split(' '));
const CAMPOS_URL_PROVADA = new Set((
  'url pagina landingpage referrer referer'
).split(' '));
const CAMPOS_UTM_SLUG = new Set((
  'utmsource utmmedium utmcampaign utmterm utmcontent gclid gbraid wbraid fbclid ctwaclid ttclid msclkid twclid lifatid epik sccid yclid rbclid dclid clickid'
).split(' '));

// Palavra conhecida pode levar numero curto, como campanha2, loja123 e
// produto-123. Palavra desconhecida com digito colado, como zebra9 e
// senha1, e codigo curto plausivel e nao e slug provado. Caixa alta
// legitima e palavra com ano, como Google, Precos, CampanhaNatal e
// BlackFriday2026, entram pela gramatica de URL abaixo.
const PALAVRAS_COM_NUMERO_PROVADAS = new Set((
  'pagina produto item secao categoria loja campanha anuncio conjunto grupo versao etapa passo parte capitulo aula modulo nivel fase dia semana mes arquivo relatorio documento planilha imagem foto servico cliente conta usuario perfil preco plano oferta curso ebook video post artigo noticia evento cidade bairro regiao modelo aparelho iphone android pixel galaxy google meta facebook instagram youtube whatsapp contato suporte vendas financeiro atendimento admin app api www portal blog site web mobile dev staging prod cdn static assets mail checkout secure evento lead venda compra pedido postal area zona setor unidade filial matriz centro norte sul leste oeste info dinheiro quente prazo decisao risco erro alerta fogo pv fixture teste'
).split(' '));
const ALFANUMERICO_VOCABULARIO_PROVADO = new Set([
  'b2b', 'b2c', 'cpc', 'ppc', 'seo', 'geo', 'html5', 'css3', 'oauth2',
  'http2', 'ipv4', 'ipv6', 'utf8', '4g', '5g',
]);

function partePalavraNumeroProvada(parte) {
  const achado = String(parte || '').toLowerCase().match(/^([a-z]+)(\d{1,4})$/);
  if (!achado) return false;
  if (ALFANUMERICO_VOCABULARIO_PROVADO.has(achado[0])) return true;
  if (/^(?:19|20)\d{2}$/.test(achado[2])) return true;
  return PALAVRAS_COM_NUMERO_PROVADAS.has(achado[1]);
}

function segmentoSlugProvado(segmento, anteriores = []) {
  const seg = String(segmento || '').toLowerCase();
  if (/^[a-z]+$/.test(seg)) return true;
  if (/^(?:19|20)\d{2}$/.test(seg)) return true;
  if (/^\d{1,6}$/.test(seg)) {
    const palavras = anteriores.filter((parte) => /^[a-z]+$/.test(parte));
    return palavras.length >= 2
      || palavras.some((parte) => PALAVRAS_COM_NUMERO_PROVADAS.has(parte))
      || /^(?:19|20)\d{2}$/.test(seg);
  }
  if (/^[a-z]\d{1,2}$/.test(seg)) return true;
  if (partePalavraNumeroProvada(seg)) return true;
  if (/^(?:19|20)\d{2}[a-z]+$/.test(seg)) return true;
  return false;
}

// Slug provado: palavras com hifen ou sublinhado, ano, numero depois de
// palavra conhecida ou de frase com duas palavras e palavra conhecida
// com numero curto. Codigo curto desconhecido nao e slug provado.
function slugProvado(valor) {
  const texto = String(valor || '').trim();
  if (!texto || texto.length > 80) return false;
  if (!/^[a-z0-9]+(?:[-_][a-z0-9]+)*$/.test(texto)) return false;
  const segmentos = texto.split(/[-_]/);
  if (!segmentos.some((seg) => /[a-z]/.test(seg))) return false;
  return segmentos.every((seg, indice) => segmentoSlugProvado(seg, segmentos.slice(0, indice)));
}

function nomeProvado(valor) {
  const texto = normalizarConfundiveis(valor).trim();
  if (!texto || texto.length > 80) return false;
  if (slugProvado(texto)) return true;
  const tokens = texto.split(/[\s-]+/).filter(Boolean);
  if (!tokens.length || tokens.length > 8) return false;
  return tokens.every((token) => /^[\p{L}]+$/u.test(token)
    || /^(?:19|20)\d{2}$/.test(token)
    || /^\d{1,3}$/.test(token));
}

function emailLimpo(valor) {
  const texto = String(valor || '').trim().toLowerCase();
  if (!texto || texto.length > 254 || /\s/.test(texto)) return false;
  const achado = texto.match(/^([a-z0-9]+(?:[._%+-][a-z0-9]+)*)@([a-z0-9-]+(?:\.[a-z0-9-]+)+)$/);
  if (!achado || achado[1].length > 64) return false;
  const rotulos = achado[2].split('.');
  if (!/^[a-z]{2,24}$/.test(rotulos.at(-1))) return false;
  return rotulos.every((rotulo) => rotulo.length >= 1 && rotulo.length <= 63
    && /^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$/.test(rotulo));
}

function idProvado(valor) {
  const texto = String(valor || '').trim();
  if (/^(?:aprovacao|autocriacao|evento|alerta|decisao|lead)_[a-f0-9]{16}(?:_\d+)?$/.test(texto)) return true;
  if (/^\d{1,6}$/.test(texto)) return true;
  if (!/^[a-z][a-z0-9_-]{0,40}$/.test(texto)) return false;
  if (/\d{5,}/.test(texto)) return false;
  const segmentosId = texto.split(/[-_]/);
  return segmentosId.every((seg, indice) => segmentoSlugProvado(seg, segmentosId.slice(0, indice)) || /^[a-z]+$/.test(seg));
}

function dataProvada(valor) {
  const texto = String(valor || '').trim();
  return /^\d{4}-\d{2}-\d{2}$/.test(texto)
    || /^\d{2}[/.-]\d{2}[/.-]\d{4}$/.test(texto)
    || /^\d{4}-\d{2}-\d{2}[t ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:z|[+-]\d{2}:?\d{2})?$/i.test(texto)
    || /^\d{1,2}:\d{2}(?::\d{2})?$/.test(texto)
    || /^\d{4}-\d{2}$/.test(texto);
}

function telefoneProvado(valor) {
  const digitos = String(valor || '').replace(/\D/g, '');
  return /^(?:55)?\d{10,11}$/.test(digitos);
}

function cnpjProvado(valor) {
  const digitos = String(valor || '').replace(/\D/g, '');
  return /^\d{14}$/.test(digitos);
}



// URL inteira na forma provada, 18/12/2026: esquema, host, usuario
// simples, caminho, query e fragmento so nas formas slug provadas.
// Segredo em caminho, userinfo sem senha, parametro matriz, query fora
// da excecao e fragmento com codigo bloqueiam a URL inteira em qualquer
// destino, e o erro do coletor mascara a URL inteira.
const PARAMETROS_QUERY_PROVADOS = new Set((
  'q query utm_source utm_medium utm_campaign utm_term utm_content gclid gbraid wbraid fbclid ctwa_clid ttclid msclkid twclid li_fat_id epik sccid yclid rbclid dclid page pagina ref origem source medium campaign termo term content conteudo lang idioma sort ordem view tab aba step etapa plano plan tema theme topico topic assunto subject periodo period categoria category busca search'
).split(' '));

// Gramatica de segmento de URL por posicao, volta 4: URL comum so em
// rotas e vocabulario provados. Palavra pura desconhecida, como zebra,
// segmento alfanumerico desconhecido, como zebra9 e senha1, bloqueia a
// URL inteira em caminho, query, fragmento, subdominio e usuario.
// Caixa alta legitima entra quebrando camelCase no vocabulario, como
// CampanhaNatal e BlackFriday2026. Palavra provada com ano ou numero
// curto, como campanha9 e loja123, continua forma provada.
const VOCABULARIO_URL_PROVADO = new Set((
  'inicio home pagina landing precos preco planos plano produto produtos servico servicos contato sobre blog artigo artigos noticia noticias campanha campanhas black friday natal busca local loja lojas perfil conta painel dashboard dados api relatorio relatorios ajuda suporte equipe portal cliente clientes usuario usuarios cadastro entrar login logout sair senha email confirmar confirmacao convite acesso auth oauth sso google facebook meta apple microsoft github reset recuperar recuperacao verificacao validar validacao ativar ativacao magic link sign in recover confirmation verification validate activation invitation forgot redeem claim onboard onboarding setup caminho rota erro sucesso obrigado metricas arquivo arquivos documento documentos planilha imagem imagens foto fotos video videos categoria categorias item itens secao secoes area areas regiao regioes cidade cidades bairro bairros modelo modelos aparelho aparelhos iphone android pixel galaxy whatsapp instagram youtube vendas venda compra compras pedido pedidos checkout carrinho pagamento pagamentos financeiro atendimento comercial marketing trafego anuncio anuncios conjunto conjuntos grupo grupos criativo criativos palavra palavras chave chaves termo termos conteudo fonte fontes origem origens meio meios canal canais plataforma plataformas sistema sistemas interno interna externo externa publico privada privado admin app web mobile site sites dev staging prod cdn static assets mail secure info www shop store online digital presencial remoto hibrido semanal diario diaria mensal anual rotina rotinas leitura leituras resumo resumos diagnostico checklist alerta alertas tracking conversao conversoes lead leads qualificado qualificados receita receitas gasto gastos custo custos investimento investimentos orcamento orcamentos proposta propostas contrato contratos assinatura assinaturas oferta ofertas promocao promocoes desconto descontos cupom cupons frete entrega entregas devolucao devolucoes troca trocas garantia garantias privacidade termos politica politicas seguranca conformidade acessibilidade mapa mapas localizacao localizacoes endereco enderecos telefone telefones horario horarios funcionamento agenda agendamento agendamentos reserva reservas page pricing prices product service services contact about article news campaign search store stores profile account data report reports help support team customer customers user register password confirm invite invitation access recovery verification validate activation forgot redeem claim onboard onboarding setup path route error success thanks metrics file files document documents image images photo photos category item section region city model device sales sale purchase purchases order orders cart payment payments finance commercial traffic ad ads adset adsets group creative creatives keyword keywords term content source sources origin origins medium channel channels platform platforms system systems internal external public private weekly daily monthly annual routine routines reading readings summary summaries diagnostic alert alerts conversion conversions qualified revenue revenues spend costs investment investments budget budgets proposal proposals contract contracts subscription subscriptions plan plans offer offers promotion promotions discount discounts coupon coupons shipping delivery deliveries return returns exchange exchanges warranty warranties privacy policy policies security compliance accessibility map maps location locations address addresses phone phones hours schedule schedules booking bookings appointment appointments codigo code token otp pin fator verificacao confirmacao autenticador temporario stories story guide guides guia guias faq duvida duvidas pergunta perguntas novidade novidades sobre basico basica premium free pro monthly pix joao depoimentos depoimento segura seguro azul vermelho vermelha verde preto preta branco branca amarelo amarela rosa cinza marrom laranja roxo roxa dourado dourada prateado prateada bege turquesa violeta okta azure saml register cadastro confirm cpc ppc seo geo social organico pago direto referencia afiliado parceiro display shopping remarketing retargeting prospeccao cadastro suporte cache broker exemplo teste demo sandbox fixture v versao etapa passo parte capitulo aula modulo nivel fase dia semana mes ano janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro segunda terca quarta quinta sexta sabado domingo manha tarde noite hoje amanha ontem norte sul leste oeste centro zona setor unidade filial matriz annual boleto boletos cartao cartoes card cards maria ana jose carlos paulo lucas rafael bruno felipe gabriel mariana juliana fernanda camila larissa beatriz pedro thiago rodrigo marcelo andre ricardo eduardo gustavo leonardo matheus vinicius diego leandro fabio renato alexandre daniel fernando roberto antonio francisco luiz marcos historias historia cases case empresarial empresariais familiar familiares familia individual corporativo profissional credito debito fatura faturas details detalhe detalhes informacoes informacao header cabecalho autorizacao authorization semestral trimestral semanal diaria quarterly weekly daily yearly semiannual biannual quinzenal quinzenais bimestral bimestrais quinzena bimestre fortnightly biweekly trimestrais semestrais mensais anuais semanais diarios diarias manual manuais consultoria consultorias empresa empresas public vitalicio vitalicia vitalicios vitalicias lifetime mentoria mentorias recentes recente ultimas ultima instalacao instalacoes institucional institucionais cursos curso eventos evento parceiros parceiras uso usos catalogo catalogos presencial presenciais documents document files file fatura faturas invoice invoices pix tecnologia programacao design webinar workshop treinamento mentoria economia saude educacao esporte cultura ciencia arte musica moda beleza culinaria viagem turismo imoveis automoveis agricultura industria comercio logistica juridico contabilidade engenharia arquitetura psicologia nutricao fitness idiomas historia geografia matematica fisica quimica biologia literatura cinema teatro fotografia video audio dados software hardware internet redes pintura eletrica hidraulica marcenaria costura ingles espanhol frances alemao italiano portugues reembolso entrega entregas devolucao garantia suporte tecnico manutencao limpeza seguranca vigilancia transporte mudanca reforma construcao jardinagem fotografia filmagem edicao redacao traducao aulas particulares personal trainer academia clinica hospital farmacia restaurante hotel pousada aeroporto rodoviaria shopping mercado feira parque praia campo cidade bairro rua avenida praca ponte estrada rodovia corrente poupanca salario universitaria conjunta novo nova antigo antiga wiki wikis documentacao documentacoes documentation docs tutorial tutoriais central biblioteca bibliotecas catalogo catalogos extrato extratos recibo recibos comprovante comprovantes statement statements receipt receipts billing cobranca cobrancas faturamento saldo saldos credito creditos vault cofre cofres signin signup conhecimento aprendizado aprendizagem comunidade comunidades forum foruns escola escolas knowledge base carreiras carreira imprensa midia press careers jobs vagas trabalhe conosco tema topico assunto periodo nota fiscal transferencia deposito emprestimo salario imposto certificado agencia cheque dinheiro loan payroll balance salary tax certificate mortgage withdrawal routing vagas emprego empregos equipe cultura esporte tecnologia saude educacao universidade universidades treinamentos helpcenter investidores investidor sustentabilidade sustentavel holerite holerites contracheque contracheques payslip payslips pensao pensoes fgts inss previdencia comissao comissoes juros multa multas dividendo dividendos indenizacao cashback refund refunds estorno estornos beneficio beneficios aposentadoria de da do das dos e para com em no na ao aos restrita restrito restritas restritos minha meu meus minhas centro como how pagar pay emitir issue gerar baixar download consultar solicitar imprimir faculdade faculdades helpdesk capacitacao capacitacoes baseconhecimento knowledgebase centralajuda centroajuda logada logado workspace backoffice intranet console settings configuracoes configuracao preferences preferencias meus minhas meu minha pessoais pessoal administracao segunda via abrir criar encerrar reativar'
).split(' '));
// Topico publico de documento, volta 20: certidao, edital,
// passaporte, cnh, identidade, diploma, alvara, licenca, concurso
// e documentos necessarios sao tema publico sem token depois,
// token depois bloqueia em caminhoSensivelComToken.
for (const palavraTopicoUrl21 of ['transparencia', 'ouvidoria', 'renavam', 'iptu', 'ipva', 'licenciamento', 'credenciamento', 'matricula', 'matriculas', 'escolar', 'eleitor', 'titulo', 'escritura', 'hidrometro', 'medidor', 'cadastro', 'guia', 'recolhimento', 'convenio', 'dicas', 'dica', 'funciona', 'funcionam', 'entenda', 'aprenda', 'conheca', 'descubra', 'saiba', 'proteger', 'atendimento', 'licitacoes', 'licitacao', 'livro', 'livros', 'ajustes', 'privacy', 'notifications', 'notificacoes']) {
  VOCABULARIO_URL_PROVADO.add(palavraTopicoUrl21);
}
for (const palavraTopicoUrl of ['certidao', 'certidoes', 'edital', 'editais', 'passaporte', 'passaportes', 'passport', 'passports', 'cnh', 'identidade', 'identidades', 'habilitacao', 'diploma', 'diplomas', 'alvara', 'alvaras', 'licenca', 'licencas', 'concurso', 'concursos', 'vaga', 'vagas', 'emprego', 'empregos', 'necessarios', 'necessarias', 'necessario', 'necessaria', 'luz', 'agua', 'energia', 'telefone', 'internet', 'renovar', 'carteira', 'carteiras', 'wallet', 'wallets', 'billing', 'bancarios', 'bancarias', 'bancario', 'bancaria', 'privacidade']) {
  VOCABULARIO_URL_PROVADO.add(palavraTopicoUrl);
}

function tokensSegmentoUrl(parte) {
  return String(parte || '')
    .replace(/([a-z])([A-Z])/g, '$1 $2')
    .replace(/([A-Z]+)([A-Z][a-z])/g, '$1 $2')
    .replace(/([a-zA-Z])(\d)/g, '$1 $2')
    .replace(/(\d)([a-zA-Z])/g, '$1 $2')
    .split(/\s+/).filter(Boolean).map((token) => token.toLowerCase());
}
function segmentoUrlProvado(segmentoBruto, tipo = 'caminho') {
  const segmento = String(segmentoBruto || '');
  if (segmento === '') return tipo === 'caminho';
  if (segmento.length > 80 || /%|\s/.test(segmento)) return false;
  const arquivo = segmento.match(/^(.+)\.(csv|json|md|txt|pdf|html|htm|jpg|jpeg|png|gif|webp|svg|ico|xml)$/i);
  if (arquivo && tipo === 'caminho') {
    return segmentoUrlProvado(arquivo[1], tipo)
      || /^\d{4}-\d{2}-\d{2}$/.test(arquivo[1])
      || /^[a-z]+(?:-[a-z]+)*-\d{4}-\d{2}-\d{2}$/i.test(arquivo[1])
        && arquivo[1].replace(/-\d{4}-\d{2}-\d{2}$/, '').split('-')
          .every((parte) => tokensSegmentoUrl(parte).every((token) => VOCABULARIO_URL_PROVADO.has(token)));
  }
  if (/^\d+$/.test(segmento)) {
    if (tipo === 'caminho' || tipo === 'query') return segmento.length <= 6;
    if (tipo === 'fragmento') return segmento.length <= 2;
    return false;
  }
  if (!/^[a-z0-9]+(?:[-_][a-z0-9]+)*$/i.test(segmento)) return false;
  const partes = segmento.split(/[-_]/);
  if (partes.length >= 5 && partes.every((parte) => parte.length === 1)
    && partes.some((parte) => /\d/.test(parte))) return false;
  const tokens = partes.flatMap(tokensSegmentoUrl);
  return tokens.every((token, indice) => {
    if (/^[a-z]$/.test(token)) return true;
    if (VOCABULARIO_URL_PROVADO.has(token)) return true;
    if (ALFANUMERICO_VOCABULARIO_PROVADO.has(token)) return true;
    if (/^(?:19|20)\d{2}$/.test(token)) return indice > 0 || tokens.length === 1;
    if (/^\d{1,4}$/.test(token)) {
      const anteriores = tokens.slice(0, indice);
      const palavras = anteriores.filter((item) => /^[a-z]+$/.test(item));
      return palavras.length >= 1
        && palavras.every((item) => VOCABULARIO_URL_PROVADO.has(item) || /^[a-z]$/.test(item));
    }
    return false;
  });
}

function segmentoCaminhoProvado(segmento) {
  return segmentoUrlProvado(segmento, 'caminho');
}

function hostProvado(hostBruto) {
  const host = String(hostBruto || '').toLowerCase();
  if (host === 'localhost') return true;
  if (/^\d{1,3}(?:\.\d{1,3}){3}$/.test(host)) return true;
  const rotulos = host.split('.');
  if (rotulos.length < 2) return false;
  const sufixoComposto = rotulos.length >= 3
    && ['com', 'net', 'org', 'gov', 'edu', 'mil', 'art', 'blog', 'flog', 'nom', 'pro', 'srv', 'emp', 'psi', 'med', 'adv', 'arq', 'eng', 'eti', 'far', 'fm', 'ggf', 'ind', 'inf', 'jor', 'lel', 'mat', 'mus', 'not', 'ntr', 'odo', 'ppg', 'psc', 'qsl', 'rec', 'slg', 'tmp', 'trd', 'tur', 'tv', 'vet', 'vlog', 'zlg'].includes(rotulos.at(-2))
    && /^[a-z]{2}$/.test(rotulos.at(-1));
  const indiceRegistravel = sufixoComposto ? rotulos.length - 3 : rotulos.length - 2;
  if (indiceRegistravel < 0) return false;
  return rotulos.every((rotulo, indice) => {
    if (!rotulo || rotulo.length > 63 || rotulo.startsWith('-') || rotulo.endsWith('-')) return false;
    if (indice > indiceRegistravel) return /^[a-z]{2,24}$/.test(rotulo);
    if (indice === indiceRegistravel) {
      // Dominio registravel com numero e legitimo, como loja123.com.br.
      return /^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$/.test(rotulo) && /[a-z]/.test(rotulo);
    }
    // Subdominio e posicao de codigo curto: zebra9.exemplo.com bloqueia.
    return segmentoUrlProvado(rotulo, 'host');
  });
}

// Caminho sensivel, volta 5: depois de reset, confirmar, convite, login
// ou sinonimo do mesmo ato, magic-link, sign-in, recover, confirmation,
// verification, validate, activation, invitation, forgot, oauth, sso,
// redeem, claim, onboard e setup incluidos, qualquer token e
// credencial plausivel, palavra pura, campanha9 e loja123 incluidos.
// Rota publica provada e sequencia exata registrada, nao vocabulario
// publico qualquer: login ajuda, reset senha, confirmar email, convite
// equipe, acesso portal e auth google passam, magic-link ajuda nao.
// Rota restrita, volta 5: register, confirm-email, payment, checkout,
// contrato, proposta, orcamento, documento, arquivo, private, privado,
// admin, painel, dashboard, conta, perfil, usuario e cliente com
// token depois bloqueiam em caminho com barra. Sozinha, a rota passa,
// e seguinte so em vocabulario publico provado passa.
const SEGMENTOS_CAMINHO_SENSIVEL = new Set((
  'reset redefinir recuperar recuperacao recover recovery confirmar confirmacao confirmation verify verificacao verification verificar validar validacao validate validation convite invite invitation convidar login entrar signin signup ativar ativacao activation auth autenticacao autorizacao senha password token codigo otp pin acesso magiclink magic forgot oauth sso redeem claim onboard onboarding setup callback'
).split(' '));
const SEGMENTOS_ROTA_RESTRITA = new Set((
  'register cadastro confirm payment payments pagamentos pagamento checkout contrato contratos proposta propostas orcamento orcamentos documento documentos arquivo arquivos private privado privada privados admin painel dashboard conta contas perfil perfis usuario usuarios cliente clientes assinaturas assinatura subscription subscriptions financeiro financeira pedido pedidos compra compras venda vendas portal portais account accounts profile profiles customer customers user users order orders plano planos plan plans documents document files file fatura faturas invoice invoices cartao cartoes card cards pix boleto boletos extrato extratos recibo recibos comprovante comprovantes statement statements receipt receipts billing cobranca cobrancas faturamento saldo saldos credito creditos vault cofre signin signup'
).split(' '));
const VOCABULARIO_ROTA_PUBLICA = new Set((
  'ajuda help suporte support senha password email equipe time team portal cliente conta google facebook meta apple microsoft github login entrar auth acesso confirmar confirmacao convite inicio home pagina precos contato cadastro usuario verificacao validacao ativacao recuperacao reset link sign in on boarding setup onboard campanha produto rastreio postal barras area temporario temporaria risco humano pagamento relatorio relatorios metricas dados resumo diagnostico checklist alerta alertas tracking conversao conversoes leads receita receitas gasto gastos configuracao configuracoes perfil painel dashboard admin arquivo documento contrato proposta orcamento checkout register confirm privado private assinatura assinaturas plano planos profile account customer user order pedido compra venda financeiro online settings historico extrato fatura faturas cobranca cobrancas noticia noticias publico publica publicos publicas stories story guide guides guia guias sobre blog artigo artigos novidade novidades duvida duvidas pergunta perguntas faq termos privacidade servico servicos produtos categoria categorias oferta ofertas promocao promocoes basico basica premium free pro monthly pix joao depoimentos depoimento segura seguro mensal anual annual boleto boletos cartao cartoes card cards maria ana jose carlos paulo lucas rafael bruno felipe gabriel mariana juliana fernanda camila larissa beatriz pedro thiago rodrigo marcelo andre ricardo eduardo gustavo leonardo matheus vinicius diego leandro fabio renato alexandre daniel fernando roberto antonio francisco luiz marcos historias historia cases case empresarial empresariais familiar familiares familia individual corporativo profissional credito debito semestral trimestral semanal diario diaria quarterly weekly daily yearly semiannual biannual quinzenal quinzenais bimestral bimestrais quinzena bimestre fortnightly biweekly trimestrais semestrais mensais anuais semanais diarios diarias manual manuais consultoria consultorias empresa empresas public vitalicio vitalicia vitalicios vitalicias lifetime mentoria mentorias recentes recente ultimas ultima instalacao instalacoes institucional institucionais cursos curso eventos evento parceiros parceiras uso usos catalogo catalogos presencial presenciais tecnologia programacao design webinar workshop treinamento economia saude educacao esporte cultura ciencia arte musica moda beleza culinaria viagem turismo logistica contabilidade engenharia arquitetura psicologia nutricao fitness idiomas historia matematica literatura cinema fotografia software internet pintura eletrica costura ingles reembolso entrega devolucao garantia manutencao limpeza transporte reforma construcao documents document files file invoice invoices corrente poupanca salario universitaria conjunta novo nova e and'
).split(' '));
const ROTAS_PUBLICAS_EXATAS = {
  login: ['ajuda', 'suporte', 'details', 'info', 'informacoes', 'detalhes'],
  entrar: ['ajuda', 'suporte'],
  reset: ['senha', 'ajuda', 'suporte'],
  redefinir: ['senha', 'ajuda'],
  recuperar: ['senha', 'conta', 'ajuda'],
  recover: ['password', 'account', 'help'],
  recovery: ['password', 'help'],
  confirmar: ['email', 'conta', 'cadastro'],
  confirmacao: ['email'],
  confirmation: ['email'],
  verify: ['email'],
  verificacao: ['email'],
  verification: ['email'],
  validar: ['email'],
  validate: ['email'],
  validacao: ['email'],
  validation: ['email'],
  ativar: ['conta', 'email'],
  activation: ['email', 'account'],
  ativacao: ['conta', 'email'],
  convite: ['equipe'],
  invite: ['team', 'equipe'],
  invitation: ['team', 'equipe'],
  convidar: ['equipe'],
  acesso: ['portal', 'cliente', 'conta', 'ajuda'],
  auth: ['google', 'facebook', 'meta', 'apple', 'microsoft', 'github', 'header', 'cabecalho'],
  oauth: ['google', 'facebook', 'meta', 'apple', 'microsoft', 'github'],
  sso: ['google', 'microsoft', 'okta', 'azure'],
  forgot: ['password', 'senha'],
  onboard: ['equipe', 'time', 'team'],
  onboarding: ['equipe', 'time', 'team'],
  setup: ['equipe', 'time', 'team'],
  // Dominio provado depois de codigo e sinonimo, volta 5:
  // codigo_campanha, codigo_produto e codigo_rastreio sao nome de
  // campo, nao token depois de rota sensivel.
  codigo: ['campanha', 'produto', 'rastreio', 'postal', 'barras', 'area', 'risco', 'humano', 'pagamento', 'email', 'portal', 'equipe', 'cliente', 'conta', 'usuario'],
  verificacao: ['email', 'rotina', 'sistema', 'conta', 'cliente'],
  confirmacao: ['pagamento', 'email', 'pedido', 'conta', 'cliente'],
  autenticador: ['aplicativo', 'app', 'celular', 'telefone'],
  fator: ['risco', 'humano'],
  ajuda: ['login', 'conta', 'cadastro'],
  suporte: ['login', 'conta'],
  portal: ['login', 'noticias', 'ajuda', 'calendario', 'horario', 'horarios', 'preco', 'precos', 'manual', 'guia'],
};
const ESTADO_ROTA_SENSIVEL = new Set((
  'expirado expirada trocado trocada configurado configurada revogado revogada invalido invalida ausente presente ativo ativa cadastrado cadastrada aprovado aprovada enviado enviada recebido recebida solicitado solicitada gerado gerada criado criada definido definida atualizado atualizada renovado renovada assinado assinada valido valida forte segura nova novo concluido concluida pendente aguardando usado usada usados usadas inativo inativa inativos inativas removido removida removidos removidas antigo antiga antigos antigas desativado desativada bloqueado bloqueada suspenso suspensa cancelado cancelada encerrado encerrada utilizado utilizada consumido consumida expired revoked removed inactive used old'
).split(' '));
// Vocabulario publico de topico, volta 20: certidao, edital,
// documentos necessarios e segunda via conta luz sao tema publico
// sem token depois, token depois bloqueia acima.
// Topico publico de servico e documento, volta 21: portal
// transparencia, portal renavam, faq titulo eleitor, ajuda
// matricula escolar e eventos credenciamento sao tema publico
// sem token depois, token depois bloqueia.
for (const palavraRotaPublica21 of ['transparencia', 'ouvidoria', 'renavam', 'iptu', 'ipva', 'licenciamento', 'credenciamento', 'matricula', 'matriculas', 'escolar', 'eleitor', 'titulo', 'escritura', 'hidrometro', 'medidor', 'cadastro', 'guia', 'recolhimento', 'convenio', 'atendimento', 'licitacoes', 'licitacao', 'historia', 'historias', 'dicas', 'dica', 'funciona', 'funcionam', 'entenda', 'aprenda', 'conheca', 'descubra', 'saiba', 'livro', 'livros', 'de', 'da', 'do', 'das', 'dos', 'proteger', 'como']) {
  VOCABULARIO_ROTA_PUBLICA.add(palavraRotaPublica21);
}
for (const palavraRotaPublica22 of ['fiscal', 'fiscais', 'geral', 'gerais', 'segura', 'seguro', 'seguros', 'seguras', 'credito', 'creditos', 'debito', 'debitos', 'prontuario', 'prontuarios', 'auto', 'autos', 'infracao', 'infracoes', 'ficha', 'fichas', 'cadastral', 'internacao', 'ordem', 'ordens', 'servico', 'servicos', 'subscriber', 'assinante', 'assinantes', 'policyholder', 'guarantor', 'beneficiary', 'beneficiario', 'beneficiaria', 'titular', 'fiador', 'dependente', 'segurado', 'contratante', 'custody', 'custodia', 'benefit', 'beneficio', 'atendimento', 'ocorrencia', 'boletim', 'cartilha', 'palestra', 'seminario', 'workshop', 'imersao', 'bootcamp', 'masterclass', 'coletivo', 'fabrica', 'transparencia', 'ouvidoria', 'dicas', 'dica', 'guia', 'guias']) {
  VOCABULARIO_ROTA_PUBLICA.add(palavraRotaPublica22);
  VOCABULARIO_URL_PROVADO.add(palavraRotaPublica22);
}
for (const palavraRotaPublica25 of ['documentos', 'documento', 'necessarios', 'necessarias', 'calendario', 'feriados', 'feriado', 'preco', 'precos', 'bicicleta', 'bicicletas', 'onibus', 'trem', 'trens', 'metro', 'horario', 'horarios', 'manual', 'manuais', 'guia', 'guias', 'cafeteira', 'geladeira', 'liquidificador', 'pulseira', 'brinco', 'cortina', 'tapete', 'travesseiro', 'de', 'da', 'do', 'das', 'dos']) {
  VOCABULARIO_ROTA_PUBLICA.add(palavraRotaPublica25);
  VOCABULARIO_URL_PROVADO.add(palavraRotaPublica25);
}
for (const palavraRotaPublica20 of ['certidao', 'certidoes', 'edital', 'editais', 'passaporte', 'passaportes', 'passport', 'cnh', 'identidade', 'habilitacao', 'diploma', 'diplomas', 'alvara', 'alvaras', 'licenca', 'licencas', 'concurso', 'concursos', 'vaga', 'vagas', 'emprego', 'empregos', 'necessarios', 'necessarias', 'necessario', 'necessaria', 'luz', 'agua', 'energia', 'telefone', 'internet', 'gas', 'esgoto', 'celular', 'aluguel', 'condominio', 'renovar', 'empresa', 'empresas']) {
  VOCABULARIO_ROTA_PUBLICA.add(palavraRotaPublica20);
}

function tokensCaminho(segmento) {
  // CamelCase em segmento, volta 11: userAdmin, profileAdmin,
  // customerPrivate, paymentsCheckout e planoContrato quebram em
  // rota e palavra seguinte sem apagar a inicial da parte seguinte.
  return String(segmento || '')
    .replace(/([a-z0-9])([A-Z])/g, '$1 $2')
    .replace(/([A-Z]+)([A-Z][a-z])/g, '$1 $2')
    .toLowerCase().split(/[-_./\s]+/).filter(Boolean);
}
function baseTokenCaminho(token) {
  const achado = String(token || '').match(/^([a-z]+)(\d+)$/);
  return achado ? achado[1] : String(token || '');
}
function tokenSensivelCaminho(token) {
  if (SEGMENTOS_CAMINHO_SENSIVEL.has(token)) return true;
  // magic-link e sign-in quebram em dois tokens, o par e sensivel.
  if (token === 'magic' || token === 'signin') return true;
  return SEGMENTOS_CAMINHO_SENSIVEL.has(baseTokenCaminho(token));
}
// Cabeca forte de credencial em query publica, volta 16: tema
// documento boleto, fatura e extrato passa, tema senha, token,
// chave, pix e instrumento forte bloqueia.
const CABECAS_FORTES_URL = new Set((
  'senha senhas password passwords token tokens codigo codigos code codes credencial credenciais credential credentials segredo segredos secret secrets pix chave chaves key keys auth authorization autorizacao autenticacao authentication login acesso access private privada privado sessao sessoes session sessions cookie cookies jwt otp pin cvv cvc iban cpf cnpj rg passaporte passaporte passport passports'
).split(' '));
function tokenSensivelForteUrl(token) {
  return CABECAS_FORTES_URL.has(token) || CABECAS_FORTES_URL.has(baseTokenCaminho(token));
}
function tokenRestritoCaminho(token) {
  return SEGMENTOS_ROTA_RESTRITA.has(token)
    || SEGMENTOS_ROTA_RESTRITA.has(baseTokenCaminho(token));
}
// Escopo da rota, volta 14: cabeca informativa com topico restrito
// depois e pagina publica de conteudo, como faq/pagamento,
// ajuda/pedido, termos/cliente, blog/conta e noticias/cliente, e
// passa sem token de valor depois do topico. Cabeca comercial ou
// institucional com area ou documento depois, como site/documents,
// loja/fatura, loja/cartao e loja/pix, bloqueia. Preco, plano,
// assinatura e cadastro publico de curso, evento, campanha,
// webinar, workshop, treinamento e mentoria passam sem token
// depois. Conceito restrito e bilingue por conceito: documento,
// document, arquivo, file, fatura, invoice, cartao, card e pix sao
// o mesmo conceito de area. Segmento composto camelCase ou com
// hifen com restrita depois da cabeca continua bloqueando, como
// noticiasCadastro e loja-fatura, salvo par publico comercial
// como precos-e-planos. Token de valor depois de rota sensivel,
// restrita ou topico bloqueia sempre.
const CABECAS_INFORMATIVAS_URL = new Set((
  'faq ajuda suporte termos privacidade politica guia guias blog noticias noticia artigo artigos help support terms privacy policy guide guides news article articles duvidas perguntas central tutorial tutoriais conteudo historias cases depoimentos manual manuais novidades sobre wiki wikis documentacao documentacoes documentation docs conhecimento aprendizado aprendizagem learn learning academy comunidade comunidades forum foruns escola escolas curso cursos knowledge carreiras carreira imprensa vagas biblioteca bibliotecas universidade universidades treinamentos treinamento helpcenter investidores sustentabilidade faculdade faculdades helpdesk servicedesk capacitacao capacitacoes baseconhecimento knowledgebase centralajuda centroajuda instituto institutos colegio colegios formacao formacoes qualificacao qualificacoes ouvidoria'
).split(' '));
const CABECAS_EVENTO_URL = new Set((
  'cursos curso eventos evento campanha campanhas landing webinar webinars workshop workshops treinamento treinamentos mentoria mentorias aula aulas oficina oficinas congresso congressos feira feiras palestra palestras seminario seminarios imersao imersoes'
).split(' '));
const CONCEITOS_AREA_URL = new Set((
  'admin painel dashboard private privado privada privados documento documentos document documents arquivo arquivos file files fatura faturas invoice invoices cartao cartoes card cards pix checkout contrato contratos proposta propostas orcamento orcamentos portal portais boleto boletos extrato extratos recibo recibos comprovante comprovantes statement statements receipt receipts billing cobranca cobrancas faturamento checkout checkouts saldo saldos credito creditos vault vaults cofre cofres signin signup reembolso reembolsos refund refunds cashback cashbacks estorno estornos holerite holerites contracheque contracheques payslip payslips restrita restrito restritas restritos'
).split(' '));
const CONCEITOS_TOPICO_URL = new Set((
  'conta contas account accounts pagamento pagamentos payment payments pedido pedidos order orders cadastro register compra compras purchase purchases venda vendas sale sales cliente clientes customer customers usuario usuarios user users assinatura assinaturas subscription subscriptions plano planos plan plans perfil perfis profile profiles financeiro financeira'
).split(' '));
// Cabeca informativa por conceito, volta 16: comunidade, forum,
// escola, curso, base de conhecimento, knowledge, tutorial, wiki,
// documentacao, central de ajuda, manual, guia, faq, ajuda e
// suporte com topico depois passam sem token. Base so e cabeca
// informativa com conhecimento ou knowledge junto, base solta com
// documento continua bloqueando.
function cabecaInformativaUrl(tokens) {
  if (!tokens.length) return false;
  if (CABECAS_INFORMATIVAS_URL.has(tokens[0])) return true;
  // Cabeca informativa com conector e forma colada, volta 17:
  // base de conhecimento, base-de-conhecimento, centro de
  // ajuda, centro-ajuda, central de ajuda, help center e
  // helpcenter sao a mesma cabeca informativa de biblioteca,
  // universidade e treinamentos, com topico depois sem token.
  const semConector = tokens.filter((token) => !['de', 'da', 'do', 'das', 'dos', 'e', 'the', 'of'].includes(token));
  if (semConector[0] === 'base' && ['conhecimento', 'knowledge'].includes(semConector[1])) return true;
  if (semConector[0] === 'knowledge' && semConector[1] === 'base') return true;
  if (['central', 'centro', 'center', 'centre'].includes(semConector[0])
    && ['ajuda', 'help', 'suporte', 'support'].includes(semConector[1])) return true;
  if (semConector[0] === 'help' && ['center', 'centre', 'central', 'centro'].includes(semConector[1])) return true;
  if (semConector[0] === 'helpcenter') return true;
  return false;
}

// Identificador por estrutura, volta 23: cabeca de pessoa, papel
// ou documento desconhecida com valor ou token depois bloqueia
// pela forma, nao pelo nome do vizinho. Papel em portugues e
// ingles se reconhece por categoria e morfologia, participio
// como substantivo de pessoa, ante e ente, ario, ista, dor e
// eiro de pessoa, or, er, ee, ary, ant, ent e holder em ingles.
// Objeto comum provado por categoria, espaco e movel, midia e
// conteudo, produto, endereco publico, alimento,
// estabelecimento, plano comum e metafora, passa na forma exata
// e bloqueia com valor extra. Estado puro passa em qualquer
// cabeca. Padrao numero, codigo, id e registro com cabeca
// desconhecida e valor bloqueia, salvo objeto comum, metrica
// contavel plural com numero e campo estrutural provado.
const PAPEL_PESSOA23 = new Set((
  'consorciado consorciada consorciados consorciadas franqueado franqueada licenciado licenciada credenciado credenciada filiado filiada cadastrado cadastrada permissionario permissionaria outorgado outorgada cessionario cessionaria cedente cedentes requerente requerentes solicitante solicitantes participante participantes correntista correntistas acionista acionistas quotista quotistas condomino condomina condominos morador moradora moradores fornecedor fornecedora fornecedores prestador prestadora investidor investidora devedor devedora credor credora parceiro parceira herdeiro herdeira passageiro passageira conselheiro conselheira tesoureiro tesoureira vendedor vendedora comprador compradora operador operadora administrador administradora gerente gerentes diretor diretora presidente presidentes motorista motoristas artista artistas bolsista bolsistas pensionista pensionistas aposentado aposentada eleitor eleitora cidadao cidada estrangeiro estrangeira estudante estudantes professor professora medico medica enfermeiro enfermeira advogado advogada contador contadora auditor auditora consultor consultora analista analistas tecnico tecnica engenheiro engenheira arquiteto arquiteta cliente clientes usuario usuaria usuarios paciente pacientes aluno aluna alunos funcionario funcionaria servidor servidora socio socia associado associada cooperado cooperada inquilino inquilina proprietario proprietaria locatario locataria mutuario mutuaria fiador fiadora avalista avalistas titular titulares dependente dependentes beneficiario beneficiaria assinante assinantes segurado segurada contratante contratantes visitante visitantes vendor vendors supplier suppliers provider providers merchant merchants seller sellers buyer buyers customer customers client clients patient patients student students employee employees employer employers contractor contractors freelancer freelancers tenant tenants landlord landlords borrower borrowers lender lenders insurer insurers insured claimant claimants applicant applicants registrant registrants attendee attendees participant participants member members subscriber subscribers beneficiary beneficiaries guarantor guarantors policyholder policyholders owner owners partner partners shareholder shareholders stakeholder stakeholders investor investors creditor creditors debtor debtors sponsor sponsors nominee nominees licensee licensees franchisee franchisees payee payees payer payers recipient recipients sender senders driver drivers teacher teachers manager managers director directors president presidents analyst analysts specialist specialists consultant consultants auditor auditors accountant accountants lawyer lawyers doctor doctors nurse nurses engineer engineers technician technicians operator operators administrator administrators user users visitor visitors holder holders'
).split(' '));
const PAPEL_EXTRA23 = new Set((
  'segurado segurada aposentado aposentada pensionista pensionistas inquilino inquilina proprietario proprietaria locatario locataria concessionario concessionaria beneficiario beneficiaria destinatario destinataria remetente remetentes atendente atendentes paciente pacientes estudante estudantes assinante assinantes visitante visitantes comerciante comerciantes representante representantes gerente gerentes assistente assistentes dirigente dirigentes presidente presidentes concorrente concorrentes contribuinte contribuintes declarante declarantes contratante contratantes negociante negociantes feirante feirantes ambulante ambulantes viajante viajantes ocupante ocupantes habitante habitantes socio socia socios dono dona donos lider lideres chefe chefes aluno aluna alunos professor professora medico medica enfermeiro enfermeira advogado advogada engenheiro engenheira arquiteto arquiteta tecnico tecnica mecanico eletricista encanador pedreiro pintor marceneiro serralheiro vidraceiro chaveiro borracheiro funileiro tapeceiro costureira manicure cabeleireiro barbeiro tatuador fotografo designer programador desenvolvedor analista consultor assessor mentor instrutor corretor avaliador vendedor vendedora comprador compradora fornecedor fornecedora prestador prestadora investidor investidora devedor devedora credor credora herdeiro herdeira passageiro passageira parceiro parceira morador moradora condomino condomina funcionario funcionaria empresario empresaria estagiario estagiaria voluntario voluntaria mandatario mandataria signatario signataria arrendatario arrendataria depositario depositaria fiduciario fiduciaria legatario legataria donatario donataria outorgante outorgantes associado associada cooperado cooperada sindicalizado sindicalizada contratado contratada empregado empregada subordinado subordinada encarregado encarregada delegado delegada magistrado deputada deputado senadora senador governador governadora vereador vereadora prefeito prefeita ministro ministra juiz juiza promotor promotora defensor defensora procurador procuradora desembargador desembargadora conselheiro conselheira secretario secretaria tesoureiro tesoureira diretor diretora supervisor supervisora coordenador coordenadora operador operadora auditor auditora criador criadora aprovador aprovadora inspetor inspetora perito perita fiscal fiscais titular titulares responsavel responsaveis dependente dependentes conjuge conjuges esposo esposa filho filha pai mae irmao irma owner owners partner partners member members customer customers client clients user users employee employees employer employers worker workers manager managers director directors officer officers agent agents broker brokers dealer dealers seller sellers buyer buyers supplier suppliers vendor vendors merchant merchants retailer retailers wholesaler wholesalers distributor distributors manufacturer manufacturers producer producers provider providers contractor contractors consultant consultants advisor advisors investor investors shareholder shareholders stakeholder stakeholders lender lenders borrower borrowers insurer insurers insured claimant claimants applicant applicants registrant registrants attendee attendees participant participants subscriber subscribers follower followers visitor visitors guest guests resident residents tenant tenants landlord landlords homeowner homeowners creditor creditors debtor debtors payer payers payee payees nominee nominees beneficiary beneficiaries recipient recipients sender senders holder holders policyholder policyholders cardholder cardholders licensee licensees franchisee franchisees franchisor franchisors lessee lessees lessor lessors mortgagor mortgagors mortgagee mortgagees trustee trustees executor executors guardian guardians heir heirs spouse spouses dependent dependents patient patients student students teacher teachers doctor doctors nurse nurses lawyer lawyers engineer engineers driver drivers rider riders passenger passengers traveler travelers tourist tourists host hosts operator operators administrator administrators coordinator coordinators assistant assistants representative representatives delegate delegates inspector inspectors auditor auditors creator creators approver approvers leader leaders chief chiefs president presidents secretary secretaries treasurer treasurers counselor counselors trainee trainees retiree retirees interviewee interviewees consignee consignees assignee assignees appointee appointees detainee detainees examinee examinees'
).split(' '));
const DOCUMENTO23 = new Set((
  'consorcio consorcios contrato contratos apolice apolices matricula matriculas prontuario prontuarios ficha fichas ordem ordens processo processos protocolo protocolos requerimento requerimentos certidao certidoes certificado certificados diploma diplomas alvara alvaras licenca licencas escritura escrituras sinistro sinistros cadastro cadastros credencial credenciais carteirinha carteirinhas passaporte passaportes identidade identidades habilitacao habilitacoes titulo titulos registro registros documento documentos boleto boletos fatura faturas extrato extratos recibo recibos convenio convenios assinatura assinaturas conta contas cartao cartoes carteira carteiras plano planos beneficio beneficios'
).split(' '));
const OBJETO_COMUM23 = new Set((
  'quarto quartos sala salas mesa mesas cadeira cadeiras prateleira prateleiras estante estantes armario armarios gaveta gavetas andar andares corredor corredores banheiro banheiros cozinha cozinhas escritorio escritorios assento assentos poltrona poltronas sofa sofas cama camas porta portas janela janelas vaga vagas box boxes room rooms seat seats chair chairs table tables shelf shelves desk desks floor floors door doors window windows livro livros receita receitas filme filmes musica musicas jogo jogos serie series episodio episodios capitulo capitulos pagina paginas aula aulas artigo artigos noticia noticias historia historias poema poemas conto contos novela novelas book books recipe recipes movie movies song songs game games episode episodes chapter chapters page pages lesson lessons produto produtos peca pecas item itens modelo modelos categoria categorias cor cores tamanho tamanhos marca marcas sku postal area bairro bairros cidade cidades estado estados pais paises regiao regioes zona zonas distrito distritos cep turma turmas grupo grupos equipe equipes loja lojas filial filiais unidade unidades setor setores departamento departamentos projeto projetos tarefa tarefas campanha campanhas relatorio relatorios versao versoes onibus voo voos trem trens metro linha linhas canal canais ponto pontos entrega entregas desconto descontos cupom cupons voucher vouchers barras barra fonte risco humano'
).split(' '));
const ESTABELECIMENTO23 = new Set((
  'cantina cantinas padaria padarias restaurante restaurantes lanchonete lanchonetes cafeteria cafeterias pizzaria pizzarias hamburgueria hamburguerias sorveteria sorveterias acougue acougues mercearia mercearias quitanda quitandas feira feiras mercado mercados loja lojas farmacia farmacias drogaria drogarias papelaria papelarias livraria livrarias floricultura floriculturas confeitaria confeitarias barbearia barbearias salao saloes oficina oficinas academia academias escola escolas clinica clinicas hospital hospitais hotel hoteis pousada pousadas petshop petshops banca bancas quiosque quiosques barraca barracas'
).split(' '));
const ALIMENTO23 = new Set((
  'acai tomate tomates baunilha morango morangos manga mangas coco limao limoes laranja laranjas abacaxi maracuja goiaba goiabas caju banana bananas maca macas pera peras uva uvas melancia melao mamao abacate pessego ameixa cereja framboesa amora kiwi lichia roma figo castanha castanhas noz nozes pistache amendoa amendoas quinoa chia linhaca gergelim aveia cacau cafe cha leite queijo iogurte geleia mel acucar sal pimenta alho cebola cenoura batata mandioca milho ervilha lentilha feijao arroz trigo centeio'
).split(' '));
const PLANO_COMUM23 = new Set((
  'aula aulas estudo estudos treino treinos voo voos viagem viagens leitura carreira saude vida marketing negocios negocio financeiro financeira pessoal familiar empresarial individual coletivo premium basico essencial completo mensal anual leitura treino corrida natacao musculacao dieta alimentacao estudo trabalho projeto acao acoes'
).split(' '));
const TOPICO_COMUM23 = new Set((
  'restaurantes restaurante viagens viagem turismo hoteis hotel praias praia trilhas trilha receitas receita vinhos vinho cervejas cerveja cidades cidade bairros bairro museus museu parques parque escolas escola cursos curso livros livro filmes filme musicas musica jogos jogo saude beleza moda esporte esportes futebol tecnologia negocios carreira educacao cultura historia historias natureza animais plantas jardins jardim decoracao arquitetura design fotografia culinaria gastronomia'
).split(' '));
const COLETIVO23 = new Set((
  'cooperativa cooperativas associacao associacoes sindicato sindicatos fundacao fundacoes instituto institutos rede redes clube clubes comunidade comunidades coletivo coletivos federacao federacoes confederacao confederacoes alianca aliancas movimento movimentos organizacao organizacoes entidade entidades gremio gremios conselho conselhos comite comites forum foruns centro centros nucleo nucleos sociedade sociedades liga ligas uniao unioes frente frentes bloco blocos coletivo feira feiras mercado mercados escola escolas academia academias laboratorio laboratorios clinica clinicas consultoria consultorias assessoria assessorias mentoria mentorias coaching agencia agencias consultorio consultorios escritorio escritorios estudio estudios programa programas seminario seminarios workshop workshops imersao imersoes bootcamp bootcamps masterclass masterclasses fabrica fabricas curso cursos oficina oficinas palestra palestras treinamento treinamentos aulao aulaos conferencia conferencias webinar webinars evento eventos encontro encontros congresso congressos simposio simposios meetup meetups summit summits jornada jornadas trilha trilhas formacao formacoes capacitacao capacitacoes especializacao especializacoes'
).split(' '));
const ARTEFATO23 = new Set((
  'manual manuais guia guias tutorial tutoriais artigo artigos cartilha cartilhas apostila apostilas livro livros ebook ebooks podcast podcasts video videos documentario documentarios entrevista entrevistas newsletter newsletters boletim boletins revista revistas jornal jornais blog blogs historia historias dica dicas roteiro roteiros resumo resumos checklist checklists planilha planilhas template templates mapa mapas trilha trilhas aprendizagem aprendizado grupo grupos detalhe detalhes informacao informacoes info dados debate debates conversa conversas roda rodas mesa mesas'
).split(' '));
const SENSIVEL_GENITIVO23 = new Set((
  'pix saldo saldos balance conta contas account accounts senha senhas password passwords token tokens extrato extratos cartao cartoes card cards carteira carteiras wallet wallets boleto boletos fatura faturas invoice invoices credito creditos debito debitos emprestimo emprestimos financiamento financiamentos cobranca cobrancas checkout billing login signin signup credencial credenciais documento documentos contrato contratos apolice apolices matricula matriculas prontuario prontuarios ficha fichas guia guias beneficio beneficios assinatura assinaturas plano planos convenio convenios'
).split(' '));
const QUALIFICADOR_COMUM23 = new Set((
  'escolar escolares publica publico publicas publicos fiscal fiscais geral gerais digital digitais online presencial remota remoto hibrida hibrido mensal mensais anual anuais semanal semanais diario diaria diarios diarias novo nova novos novas recente recentes completo completa completos basico basica premium familiar familiares empresarial empresariais coletivo coletiva individual individuais segura seguro seguros forte fortes facil faceis simples rapido rapida rapidos saudavel saudaveis caseiro caseira artesanal artesanais organico organica natural naturais integral integrais cultural culturais educacional educacionais municipal municipais estadual estaduais federal federais nacional nacionais internacional internacionais local locais regional regionais central centrais livre livres gratuito gratuita gratis comum comuns especial especiais principal principais oficial oficiais popular populares tradicional tradicionais moderno moderna contemporaneo contemporanea historico historica turistico turistica gastronomico gastronomica culinario culinaria literario literaria musical musicais esportivo esportiva artistico artistica cientifico cientifica tecnologico tecnologica financeiro financeira administrativo administrativa comercial comerciais industrial industriais rural rurais urbano urbana ambiental ambientais social sociais politico politica economico economica juridico juridica medico medica clinico clinica hospitalar hospitalares academico academica universitario universitaria predial prediais residencial residenciais condominial condominiais luz agua energia gas telefone internet bancaria bancario plenaria ordinaria extraordinaria organizada organizado separada separado qualificada qualificado qualificadas qualificados realizada realizado executado executada consignado consignada proibida proibido seletivo seletiva estavel normalmente incidente incidentes locacao sus payroll claim mortgage insurance employee rastreio tracking interno interna externo externa publicitario publicitaria settlement payout refund chargeback license licence provado provada campo pre pago paga paid sanitario sanitaria cadastral ficha duplicada duplicado decisao decisoes positivo positiva negativo negativa disponivel bloqueado bloqueada pendente vencido vencida expirado expirada cancelado cancelada suspenso suspensa arquivado arquivada'
).split(' '));
// Objeto comum por categoria ampla, volta 24: transporte,
// instrumento, utensilio, eletronico, movel, vestuario,
// ferramenta, esporte, brinquedo e construcao sao objeto comum
// com numero ou codigo e referencia, como numero da bicicleta,
// codigo do teclado e numero da garrafa. Papel, documento e
// conta nao entram, celular e telefone ficam fora porque numero
// deles e identificador de pessoa.
const OBJETO_CATEGORIA24 = new Set((
  'bicicleta moto motocicleta carro caminhao onibus trem metro barco navio aviao patinete skate triciclo quadriciclo trailer reboque carrinho veiculo bicicleta violao guitarra piano bateria violino flauta saxofone trompete sanfona ukulele cavaquinho bandolim harpa orgao teclado garrafa copo xicara prato panela frigideira talher garfo faca colher jarra bule chaleira assadeira tabua mouse monitor notebook computador tablet impressora roteador camera fone televisao tv geladeira fogao microondas lavadora secadora sofa poltrona estante comoda escrivaninha balcao vitrine camiseta camisa calca vestido saia blusa casaco jaqueta sapato tenis sandalia bota chapeu bone bolsa mochila relogio oculos martelo alicate serrote furadeira parafusadeira trena nivel esquadro plaina formao bola raquete prancha capacete luva chuteira boneca telhado parede janela porta escada elevador garagem varanda quintal jardim piscina quadra campo praca rua avenida ponte tunel bike bicycle motorcycle truck bus train boat ship plane guitar drum violin flute bottle glass cup plate pan keyboard mouse monitor laptop computer printer router camera headphones television fridge stove couch armchair shelf shirt pants dress skirt blouse coat jacket shoe sneaker sandal boot hat bag backpack watch glasses hammer pliers saw drill ball racket helmet glove doll roof wall window door stair elevator garage balcony garden pool court field square street avenue bridge tunnel'
).split(' '));
function objetoCategoria24(token) {
  const texto = String(token || '');
  if (!texto) return false;
  if (OBJETO_CATEGORIA24.has(texto) || OBJETO_COMUM23.has(texto)) return true;
  const singular = texto.replace(/(?:oes|aes)$/, 'ao').replace(/es$/, '').replace(/s$/, '');
  return OBJETO_CATEGORIA24.has(singular) || OBJETO_COMUM23.has(singular);
}
// Objeto comum por categoria ampla, volta 25: eletrodomestico,
// movel, textil, utensilio, joia, vestuario e transporte sao
// objeto comum com numero, codigo e valor de referencia, como
// cafeteira banana, codigo da pulseira e manual de geladeira.
// Morfologia de eletrodomestico em eira e dor de aparelho nao
// vira papel de pessoa, profissao em eira e fiador continuam
// papel. Carteira, bandeira e madeira nao entram por eira.
const OBJETO_COMUM25 = new Set((
  'cafeteira cafeteiras geladeira geladeiras liquidificador liquidificadores pulseira pulseiras brinco brincos cortina cortinas tapete tapetes travesseiro travesseiros fogao fogoes forno fornos microondas freezer freezers lavadora lavadoras secadora secadoras aspirador aspiradores ventilador ventiladores umidificador umidificadores purificador purificadores processador processadores espremedor espremedores aquecedor aquecedores climatizador climatizadores torradeira torradeiras batedeira batedeiras fritadeira fritadeiras sanduicheira sanduicheiras pipoqueira pipoqueiras chaleira chaleiras panela panelas frigideira frigideiras talher talheres prato pratos copo copos xicara xicaras jarra jarras bandeja bandejas colchao colchoes sofa sofas poltrona poltronas almofada almofadas lencol lencois cobertor cobertores edredom edredons toalha toalhas colar colares anel aneis relogio relogios tornozeleira tornozeleiras alianca aliancas camisa camisas calca calcas vestido vestidos saia saias blusa blusas jaqueta jaquetas tenis sapato sapatos bota botas chapeu chapeus bone bones oculos mochila mochilas bolsa bolsas mala malas guarda chuva onibus trem trens metro metros barco barcos navio navios aviao avioes bicicleta bicicletas moto motos carro carros caminhao caminhoes geladeira fogao televisao televisoes tv computador computadores notebook notebooks teclado teclados mouse mouses monitor monitores impressora impressoras camera cameras lampada lampadas luminaria luminarias espelho espelhos quadro quadros vaso vasos planta plantas livro livros caderno cadernos caneta canetas lapis borracha borrachas regua reguas tesoura tesouras cola colas papel papeis caixa caixas sacola sacolas garrafa garrafas lata latas pote potes balde baldes vassoura vassouras rodo rodos pano panos sabao saboes shampoo shampoos perfume perfumes creme cremes escova escovas pente pentes secador secadores prancha pranchas barbeador barbeadores depilador depiladores massageador massageadores esteira esteiras bicicleta haltere halteres colchonete colchonetes bola bolas raquete raquetes prancha skate skates patins patinete patinetes violao violoes guitarra guitarras piano pianos bateria baterias violino violinos flauta flautas saxofone saxofones trompete trompetes teclado orgao orgaos'
).split(' '));
function objetoComum25(token) {
  const texto = String(token || '');
  if (!texto) return false;
  if (['fonte', 'fontes', 'cupom', 'cupons', 'voucher', 'vouchers', 'codigo', 'codigos', 'senha', 'senhas', 'token', 'tokens', 'chave', 'chaves', 'pix', 'garantia', 'garantias', 'desconto', 'descontos', 'verificador', 'verificadores', 'validador', 'validadores', 'autenticador', 'autenticadores', 'passageira', 'passageiras', 'passageiro', 'passageiros', 'temporaria', 'temporarias', 'temporario', 'temporarios', 'efemera', 'efemeras', 'efemero', 'provisoria', 'provisorias', 'provisorio', 'serie', 'series', 'serial', 'imei', 'chassi', 'placa', 'placas', 'matricula', 'matriculas', 'renavam'].includes(texto)) return false;
  if (OBJETO_COMUM25.has(texto) || objetoCategoria24(texto)) return true;
  const singular = texto.replace(/(?:oes|aes)$/, 'ao').replace(/es$/, '').replace(/s$/, '');
  if (OBJETO_COMUM25.has(singular)) return true;
  if (/(?:ficador|pirador|tilador|midificador|rificador|cessador|premedor|quecedor|sfriador|matizador|secador|barbeador|depilador|massageador)$/.test(texto)) return true;
  // Utensilio de cozinha por morfologia, volta 26: dor de verbo
  // de cozinha, escorredor, ralador, abridor, coador, fatiador e
  // descascador, e objeto comum com numero, codigo e banana.
  // Dor de pessoa, fiador e cobrador, nao entra porque o radical
  // nao e verbo de cozinha.
  if (/^(?:escorr|ral|abr|coad|fati|descasc|amass|esprem|bat|peg|mistur|tritur|moed|peneir|assadeir|escorred|fritad|grelh|torr|moid|picad|cortad|lavad|enxagu|ferv|cozinh|temper|serv|armazen|conserv|congel|descongel|aquec|esfri|umidific|purific|aspir|ventil|climatiz|liquidific|process|centrifug|sorveteir|pipoqueir|sanduicheir|cafeteir|chaleir|torradeir|batedeir|fritadeir)/.test(texto)
    && /(?:dor|dora|dores|doras|deira|deiras|eiro|eiros)$/.test(texto)) return true;
  if (/(?:eira|eiras)$/.test(texto)
    && !['carteira', 'carteiras', 'bandeira', 'bandeiras', 'madeira', 'madeiras', 'poeira', 'maneira', 'ladeira', 'fileira', 'beira', 'enfermeira', 'enfermeiras', 'cozinheira', 'faxineira', 'cabeleireira', 'parteira', 'costureira', 'lavadeira', 'passadeira', 'bordadeira', 'rendeira', 'oleira', 'vidraceira'].includes(texto)) return true;
  return false;
}
for (const palavraObjetoUrl25 of ['onibus', 'trem', 'metro', 'barco', 'navio', 'aviao', 'bicicleta', 'moto', 'carro', 'caminhao', 'cafeteira', 'geladeira', 'liquidificador', 'pulseira', 'brinco', 'cortina', 'tapete', 'travesseiro', 'horario', 'horarios']) {
  VOCABULARIO_URL_PROVADO.add(palavraObjetoUrl25);
  VOCABULARIO_ROTA_PUBLICA.add(palavraObjetoUrl25);
}
function papelPessoa23(token) {
  const texto = String(token || '');
  if (!texto || OBJETO_COMUM23.has(texto) || ESTABELECIMENTO23.has(texto)
    || ALIMENTO23.has(texto) || TOPICO_COMUM23.has(texto)) return false;
  if (PAPEL_PESSOA23.has(texto) || PAPEL_EXTRA23.has(texto)) return true;
  const naoPessoa = new Set(['cuidado', 'estado', 'resultado', 'feriado', 'recado', 'dado', 'dados', 'lado', 'modo', 'metodo', 'periodo', 'calendario', 'horario', 'salario', 'armario', 'aniversario', 'diario', 'questionario', 'inventario', 'cenario', 'comentario', 'formulario', 'relatorio', 'territorio', 'auditorio', 'observatorio', 'prateleira', 'cadeira', 'carteira', 'geladeira', 'cafeteira', 'torradeira', 'batedeira', 'fritadeira', 'lavadora', 'secadora', 'impressora', 'calculadora', 'computador', 'celular', 'motor', 'sensor', 'contador', 'indicador', 'marcador', 'roteador', 'servidor', 'container', 'center', 'centre', 'water', 'paper', 'number', 'order', 'other', 'over', 'under', 'after', 'before', 'letter', 'matter', 'member', 'calendario', 'itinerario', 'vocabulario', 'dicionario', 'glossario', 'sumario', 'vestiario', 'fraldario', 'bercario', 'aquario', 'planetario', 'santuario', 'relicario', 'mostruario', 'arquivado', 'arquivada', 'expirado', 'expirada', 'cancelado', 'cancelada', 'suspenso', 'suspensa', 'bloqueado', 'bloqueada', 'vencido', 'vencida', 'aprovado', 'aprovada', 'reprovado', 'reprovada', 'registrado', 'registrada', 'confirmado', 'confirmada', 'liberado', 'liberada', 'renovado', 'renovada', 'atualizado', 'atualizada', 'emitido', 'emitida', 'publicado', 'publicada', 'criado', 'criada', 'gerado', 'gerada', 'enviado', 'enviada', 'recebido', 'recebida', 'solicitado', 'solicitada', 'concluido', 'concluida', 'finalizado', 'finalizada', 'iniciado', 'iniciada', 'encerrado', 'encerrada', 'desativado', 'desativada', 'ativado', 'ativada', 'validado', 'validada', 'verificado', 'verificada', 'assinado', 'assinada', 'quitado', 'quitada', 'liquidado', 'liquidada', 'perdido', 'perdida', 'encontrado', 'encontrada', 'detectado', 'detectada', 'informado', 'informada', 'declarado', 'declarada', 'apresentado', 'apresentada', 'devolvido', 'devolvida', 'recusado', 'recusada', 'negado', 'negada', 'rejeitado', 'rejeitada', 'autorizado', 'autorizada', 'homologado', 'homologada', 'inativo', 'inativa', 'ativo', 'ativa', 'expired', 'suspended', 'cancelled', 'canceled', 'archived', 'blocked', 'approved', 'rejected', 'delivered', 'shipped', 'received', 'created', 'updated', 'removed', 'deleted', 'verified', 'confirmed', 'registered', 'completed', 'terminated', 'revoked', 'returned', 'locked', 'unlocked', 'closed', 'opened', 'issued', 'signed', 'validated', 'activated', 'deactivated']);
  if (naoPessoa.has(texto)) return false;
  if (texto.length >= 6 && /(?:ista|istas)$/.test(texto)
    && !['lista', 'listas', 'vista', 'vistas', 'pista', 'pistas', 'entrevista', 'entrevistas', 'revista', 'revistas', 'conquista', 'conquistas'].includes(texto)) return true;
  if (texto.length >= 5 && /(?:holder|holders|keeper|keepers)$/.test(texto)) return true;
  if (texto.length >= 5 && /(?:ee|ees)$/.test(texto)
    && !['coffee', 'toffee', 'tree', 'free', 'three', 'agree', 'degree', 'guarantee', 'committee', 'fee', 'see', 'pedigree', 'jamboree', 'marquee', 'matinee', 'negligee', 'oversee', 'foresee', 'squeegee'].includes(texto)) return true;
  return false;
}
function cabecaIdentificador23(token) {
  return papelPessoa23(token) || DOCUMENTO23.has(String(token || ''))
    || papelJuridico25(token) || documentoJuridico25(token);
}
for (const palavraComumUrl23 of ['calendario', 'escolar', 'agenda', 'horario', 'atendimento', 'transparencia', 'publica', 'publico', 'ouvidoria', 'restaurantes', 'viagens', 'turismo', 'cantina', 'aula', 'estudo', 'cultural', 'frequentes', 'perguntas', 'receitas', 'faceis', 'facil', 'simples', 'rapido', 'saudavel', 'caseiro', 'artesanal', 'organico', 'natural', 'integral', 'tecnologia', 'educacao', 'cultura', 'natureza', 'decoracao', 'arquitetura', 'fotografia', 'culinaria', 'gastronomia', 'esporte', 'esportes', 'beleza', 'moda', 'feriados', 'feriado', 'provas', 'prova', 'eventos', 'evento', 'aulas', 'parques', 'praias', 'hoteis', 'museus', 'cidades', 'bairros', 'livros', 'filmes', 'musicas', 'jogos', 'festas', 'shows', 'teatros', 'cinemas', 'feiras', 'lojas', 'trilhas', 'funcionamento', 'historia', 'educacao', 'saude', 'negocios', 'carreira', 'como', 'pagar', 'emitir', 'baixar', 'abrir', 'criar', 'encerrar', 'reativar', 'segunda', 'via', 'boleto', 'fatura', 'extrato', 'conta', 'ajuda', 'guia']) {
  VOCABULARIO_URL_PROVADO.add(palavraComumUrl23);
  VOCABULARIO_ROTA_PUBLICA.add(palavraComumUrl23);
}

function caminhoSensivelComToken(segmentosBrutos, opcoes = {}) {
  const segmentos = (segmentosBrutos || []).filter((segmento) => segmento !== '');
  const itens = [];
  segmentos.forEach((segmento, indiceSegmento) => {
    tokensCaminho(segmento).forEach((token, posicao) => {
      itens.push({ token, indiceSegmento, posicao });
    });
  });
  const tokensTodos = itens.map((item) => item.token);
  // Valor de alimento junto a cabeca desconhecida na URL, volta
  // 26: faq mandado banana e faq banana mandado bloqueiam pela
  // posicao igual ao texto, qualquer que seja a cabeca juridica
  // nova. Horario de trem, manual de frigideira e receita de
  // banana passam porque o vizinho e categoria publica provada.
  for (const segmento26 of segmentos) {
    const tokensSegmento26 = tokensCaminho(segmento26);
    if (tokensSegmento26.length < 2 || tokensSegmento26.length > 4) continue;
    if (!tokensSegmento26.some((token) => ALIMENTO23.has(token))) continue;
    const desconhecidoUrl26 = tokensSegmento26.some((token) => !ALIMENTO23.has(token)
      && !objetoComum25(token) && !OBJETO_COMUM23.has(token)
      && !ESTABELECIMENTO23.has(token) && !TOPICO_COMUM23.has(token)
      && !PLANO_COMUM23.has(token) && !QUALIFICADOR_COMUM23.has(token)
      && !ARTEFATO23.has(token) && !VOCABULARIO_ROTA_PUBLICA.has(token)
      && !VOCABULARIO_URL_PROVADO.has(token) && !ESTADO_ROTA_SENSIVEL.has(token)
      && !['de', 'do', 'da', 'dos', 'das', 'e', 'the', 'of', 'para', 'com', 'sem', 'horario', 'horarios', 'manual', 'guia', 'receita', 'receitas', 'preco', 'precos', 'codigo', 'numero', 'faq', 'blog', 'portal', 'ajuda', 'suporte', 'calendario', 'agenda', 'roteiro', 'mapa', 'tutorial', 'cartilha', 'apostila', 'noticias', 'revista', 'jornal', 'bolo', 'suco', 'torta', 'sopa', 'salada', 'molho', 'doce', 'geleia', 'vitamina', 'sorvete', 'pudim', 'mousse', 'creme', 'pao', 'bolo'].includes(token)
      && /^[a-z]{3,}$/.test(token));
    if (desconhecidoUrl26) return true;
  }
  // Topico publico e valor antes do papel na URL, volta 24:
  // portal calendario de feriados, blog guia de museus, agenda
  // de eventos e horario de aulas sao cabeca informativa com
  // topico comum plural depois de conector, sem valor, pagina
  // publica. Valor antes de papel no mesmo segmento, como
  // banana cotista, bloqueia pela posicao igual ao texto.
  const cabecaInformativa24 = ['calendario', 'guia', 'agenda', 'horario', 'manual', 'roteiro', 'mapa', 'blog', 'portal', 'faq', 'ajuda', 'suporte', 'noticias', 'revista', 'jornal', 'tutorial', 'cartilha', 'apostila'];
  const topicoPublico24 = (token) => TOPICO_COMUM23.has(token)
    || OBJETO_COMUM23.has(token) || objetoCategoria24(token)
    || ESTABELECIMENTO23.has(token) || ALIMENTO23.has(token)
    || PLANO_COMUM23.has(token) || QUALIFICADOR_COMUM23.has(token)
    || VOCABULARIO_ROTA_PUBLICA.has(token)
    || ['feriados', 'feriado', 'provas', 'prova', 'eventos', 'evento', 'aulas', 'aula', 'parques', 'praias', 'hoteis', 'museus', 'restaurantes', 'viagens', 'receitas', 'cidades', 'bairros', 'escolas', 'cursos', 'livros', 'filmes', 'musicas', 'jogos', 'festas', 'shows', 'teatros', 'cinemas', 'feiras', 'mercados', 'lojas', 'praias', 'trilhas', 'vinhos', 'cervejas', 'animais', 'plantas', 'jardins', 'atendimento', 'funcionamento', 'escolar', 'cultural', 'publica', 'publico', 'geral', 'frequentes', 'perguntas', 'faceis', 'historia', 'turismo', 'educacao', 'cultura', 'natureza', 'esporte', 'esportes', 'beleza', 'moda', 'saude', 'tecnologia', 'negocios', 'carreira', 'gastronomia', 'culinaria', 'fotografia', 'arquitetura', 'decoracao', 'como', 'pagar', 'emitir', 'baixar', 'abrir', 'criar', 'encerrar', 'reativar', 'segunda', 'via', 'boleto', 'fatura', 'extrato', 'conta', 'ajuda', 'guia'].includes(token);
  const semCabeca24 = tokensTodos.filter((token) => !['portal', 'blog', 'faq', 'ajuda', 'suporte'].includes(token));
  if (semCabeca24.length >= 3
    && cabecaInformativa24.includes(semCabeca24[0])
    && ['de', 'do', 'da', 'dos', 'das', 'para', 'of', 'for'].includes(semCabeca24[1])
    && semCabeca24.slice(2).every((token) => topicoPublico24(token)
      || ['de', 'do', 'da', 'dos', 'das', 'e', 'the', 'of'].includes(token))
    && !semCabeca24.slice(2).some((token) => cabecaIdentificador23(token)
      && !TOPICO_COMUM23.has(token))) return false;
  for (const segmento24 of segmentos) {
    const tokensSegmento24 = tokensCaminho(segmento24);
    if (tokensSegmento24.length >= 2
      && cabecaIdentificador23(tokensSegmento24.at(-1))
      && !cabecaInformativa24.includes(tokensSegmento24[0])
      && tokensSegmento24.slice(0, -1).some((token) => ALIMENTO23.has(token)
        || (!QUALIFICADOR_COMUM23.has(token)
        && !ESTADO_ROTA_SENSIVEL.has(token)
        && !topicoPublico24(token)
        && !['novo', 'nova', 'antigo', 'antiga', 'grande', 'pequeno', 'pequena', 'bom', 'boa', 'primeiro', 'primeira', 'outro', 'outra', 'mesmo', 'mesma', 'principal', 'unico', 'unica', 'senior', 'junior', 'founding', 'former', 'honorary', 'lifetime', 'new', 'active'].includes(token)))) return true;
  }
  // Token depois de cabeca de pessoa, papel ou documento, volta
  // 23: faq consorciado banana, portal franqueado token, ajuda
  // vendor banana e consorciado banana bloqueiam pela posicao do
  // token depois da cabeca, mesmo sob cabeca informativa que
  // prova topico. Qualificador comum, estado, ano e vocabulario
  // publico depois continuam pagina de conteudo, como portal
  // calendario escolar e blog receitas faceis.
  for (let indiceCabeca23 = 0; indiceCabeca23 < segmentos.length - 1; indiceCabeca23 += 1) {
    const tokensCabeca23 = tokensCaminho(segmentos[indiceCabeca23]);
    if (tokensCabeca23.length !== 1 || !cabecaIdentificador23(tokensCabeca23[0])) continue;
    const seguintes23 = segmentos.slice(indiceCabeca23 + 1).flatMap(tokensCaminho);
    if (!seguintes23.length) continue;
    if (seguintes23.every((token) => QUALIFICADOR_COMUM23.has(token)
      || OBJETO_COMUM23.has(token) || ESTABELECIMENTO23.has(token)
      || TOPICO_COMUM23.has(token)
      || VOCABULARIO_ROTA_PUBLICA.has(token)
      || ESTADO_ROTA_SENSIVEL.has(token)
      || /^(?:19|20)\d{2}$/.test(token)
      || ['de', 'da', 'do', 'das', 'dos', 'e', 'the', 'of'].includes(token))) continue;
    return true;
  }
  // Excecao exata nao abre prefixo, volta 22: faq billing passa,
  // faq billingg, billing ajuda e vizinho colado de area
  // financeira ou privada bloqueia. Qualificador publico colado
  // conhecido nao entra nesta regra.
  const hastesArea22 = ['billing', 'faturamento', 'carteira', 'wallet', 'saldo', 'balance', 'holerite', 'payroll', 'checkout', 'signin', 'signup', 'privacidade', 'privacy', 'security', 'seguranca', 'settings', 'configuracoes', 'preferencias', 'notifications', 'notificacoes', 'conta', 'account', 'perfil', 'profile', 'assinatura', 'subscription', 'pagamento', 'payment', 'fatura', 'invoice', 'boleto', 'extrato', 'documento', 'prontuario', 'subscriber', 'policyholder'];
  for (const token22 of tokensTodos) {
    for (const haste22 of hastesArea22) {
      if (token22.length > haste22.length && token22.startsWith(haste22)) {
        const resto22 = token22.slice(haste22.length);
        if (!['s', 'es', 'fiscal', 'geral', 'segura', 'seguro', 'credito', 'debito', 'digital', 'online', 'publico', 'publica', 'comum', 'central', 'empresarial', 'familiar', 'individual', 'coletivo', 'premium', 'basico', 'completo', 'corrente', 'poupanca', 'salario', 'conjunta', 'saude', 'vida', 'auto', 'residencial', 'to', 'tos', 'ta', 'tas'].includes(resto22)) return true;
      }
    }
  }
  const sequenciasPublicasProvadas = new Set(
    Object.entries(ROTAS_PUBLICAS_EXATAS)
      .flatMap(([inicio, seguintes]) => seguintes.map((seguinte) => `${inicio}-${seguinte}`)),
  );
  const sequenciaExata = sequenciasPublicasProvadas.has(tokensTodos.join('-'));
  const parPublicoComercial = (anterior, token) => {
    const preco = ['precos', 'preco', 'pricing', 'prices', 'price'];
    const plano = ['planos', 'plano', 'plans', 'plan', 'assinatura', 'assinaturas', 'subscription', 'subscriptions'];
    return (preco.includes(anterior) && plano.includes(token))
      || (plano.includes(anterior) && preco.includes(token));
  };
  // Area privada por conceito, volta 17: area restrita, area do
  // cliente, minha conta e private area bloqueiam mesmo depois
  // de ajuda ou outra cabeca informativa, sem token depois.
  const tokensSemConector = tokensTodos.filter((token) => !['de', 'da', 'do', 'das', 'dos', 'e', 'the', 'of'].includes(token));
  for (let indiceArea = 0; indiceArea + 1 < tokensSemConector.length; indiceArea += 1) {
    const parArea = `${tokensSemConector[indiceArea]} ${tokensSemConector[indiceArea + 1]}`;
    if (['area restrita', 'area restrito', 'area cliente', 'area clientes', 'minha conta', 'meu perfil', 'private area', 'restricted area', 'customer area', 'client area', 'my account', 'minha area', 'area logada', 'area logado', 'meu workspace', 'minha workspace', 'area privada', 'area privativa', 'my workspace', 'logged area'].includes(parArea)) return true;
  }
  // Area privada por conceito, volta 18: backoffice, intranet,
  // console, workspace, settings e configuracoes depois de
  // qualquer cabeca, ajuda incluida, e conta e perfil depois de
  // cabeca de ajuda, suporte, help e support, sao area privada,
  // nao topico de conteudo. Conta e perfil depois de faq, blog,
  // guia e manual continuam topico sem token depois.
  const areaPrivadaForteUrl = new Set(['backoffice', 'intranet', 'console', 'workspace', 'workspaces', 'settings', 'configuracoes', 'configuracao', 'preferences', 'preferencias', 'logada', 'logado', 'administracao', 'financeiro', 'financeira', 'finance']);
  // Area privada por conceito de dado pessoal, volta 19: meus
  // dados, dados pessoais, minhas informacoes e meu documento
  // depois de qualquer cabeca, ajuda incluida, sao area privada,
  // nao topico de conteudo. Administracao e financeiro como area
  // bloqueiam depois de qualquer cabeca na mesma regra acima.
  for (let indiceDado = 0; !opcoes.somenteForte && indiceDado + 1 < tokensSemConector.length; indiceDado += 1) {
    const parDado = `${tokensSemConector[indiceDado]} ${tokensSemConector[indiceDado + 1]}`;
    if (['meus dados', 'minhas informacoes', 'meus documentos', 'minha conta', 'meu perfil', 'meu documento', 'dados pessoais', 'dados pessoal', 'informacoes pessoais', 'dados privados', 'dados privadas', 'my data', 'personal data', 'my documents'].includes(parDado)) return true;
  }
  const cabecaAjudaUrl = ['ajuda', 'suporte', 'help', 'support', 'helpcenter', 'helpdesk', 'centralajuda', 'centroajuda'].includes(tokensTodos[0])
    || (['central', 'centro', 'center', 'centre'].includes(tokensSemConector[0])
      && ['ajuda', 'help', 'suporte', 'support'].includes(tokensSemConector[1]));
  for (let indice = 1; !opcoes.somenteForte && indice < tokensTodos.length; indice += 1) {
    const base = baseTokenCaminho(tokensTodos[indice]);
    if (areaPrivadaForteUrl.has(base)) return true;
    if (cabecaAjudaUrl && ['conta', 'contas', 'perfil', 'perfis', 'account', 'accounts', 'profile', 'profiles'].includes(base)) return true;
  }
  // Area privada por conceito financeiro e pessoal, volta 20:
  // billing, faturamento, carteira, wallet, saldo, balance,
  // holerite, payroll e lista plural de documento ou pagamento
  // depois de qualquer cabeca sao area, nao topico. Singular de
  // documento, boleto, fatura, extrato, invoice e pagamento,
  // continua topico publico sem token depois. Faq billing e
  // excecao provada antiga e estreita. Dados bancarios, dados
  // pessoais e privacidade com dados sao area pessoal.
  const areaFinanceiraPessoalUrl = new Set((
    'billing faturamento carteira carteiras wallet wallets saldo saldos balance balances holerite holerites contracheque contracheques payslip payslips payroll fgts inss irpf honorarios vault vaults cofre cofres checkout checkouts signin signup pagamentos invoices faturas boletos extratos recibos comprovantes statements receipts cartoes cards assinaturas pedidos contas perfis usuarios clientes cobrancas transferencias depositos saques withdrawals emprestimos loans financiamentos mortgages salarios pensoes beneficios reembolsos estornos comissoes multas dividendos aposentadorias'
  ).split(' '));
  const documentoTopicoUrl = new Set((
    'certidao certidoes edital editais passaporte passaportes passport passports cnh rg cpf cnpj identidade identidades habilitacao diploma diplomas certificado certificados alvara alvaras licenca licencas concurso concursos vaga vagas emprego empregos documento documentos credenciamento credenciamentos licenciamento licenciamentos renavam iptu ipva escritura escrituras hidrometro medidor matricula matriculas titulo eleitor cadastro guia recolhimento convenio carteirinha protocolo requerimento inscricao registro prontuario prontuarios auto autos infracao infracoes ficha fichas cadastral internacao ordem ordens servico servicos subscriber subscribers assinante assinantes policyholder policyholders guarantor guarantors beneficiary beneficiaries beneficiario beneficiaria titular titulares fiador fiadores dependente dependentes segurado segurados contratante contratantes custody custodia benefit beneficio beneficios atendimento ocorrencia boletim sinistro sinistros apolice apolices contrato contratos outorga autorizacao permissao concessao atestado laudo exame'
  ).split(' '));
  const cabecaPublicaTopicoUrl = cabecaInformativaUrl(tokensTodos)
    || ['portal', 'portais', 'evento', 'eventos', 'events', 'blog', 'noticias', 'noticia', 'artigo', 'artigos', 'comunidade', 'comunidades', 'forum', 'foruns', 'escolas', 'cursos'].includes(tokensTodos[0]);
  // Area privada de configuracao, volta 21: configuracoes
  // privacidade, settings privacy, preferencias notificacoes e
  // ajustes seguranca sao area privada pela cabeca, nao topico.
  // Configuracoes ajuda e suporte continuam pagina de ajuda.
  if (!opcoes.somenteForte
    && ['configuracoes', 'configuracao', 'settings', 'preferencias', 'preferences', 'ajustes'].includes(tokensTodos[0])
    && tokensTodos.length >= 2
    && !['ajuda', 'suporte', 'help', 'support', 'como', 'guia', 'tutorial', 'manual', 'faq', 'sobre', 'termos'].includes(tokensTodos[1])) return true;
  for (let indiceArea20 = 1; !opcoes.somenteForte && indiceArea20 < tokensTodos.length; indiceArea20 += 1) {
    const baseArea20 = baseTokenCaminho(tokensTodos[indiceArea20]);
    const anteriorArea20 = tokensTodos[indiceArea20 - 1];
    const fraseTopicoAntes = ['segunda', 'via', 'como', 'how', 'renovar', 'abrir', 'criar', 'emitir', 'pagar', 'baixar', 'solicitar', 'consultar'].includes(anteriorArea20)
      || (anteriorArea20 === 'via' && tokensTodos[indiceArea20 - 2] === 'segunda');
    const singularArea21 = baseArea20.replace(/s$/, '');
    const fraseConteudo21 = indiceArea20 === tokensTodos.length - 1
      && cabecaPublicaTopicoUrl
      && tokensTodos.slice(1, indiceArea20).some((token) => ['historia', 'historias', 'dicas', 'dica', 'como', 'funciona', 'funcionam', 'entenda', 'aprenda', 'tudo', 'sobre', 'guia', 'manual', 'tutorial', 'artigo', 'artigos', 'noticias', 'novidades', 'duvidas', 'perguntas', 'conheca', 'descubra', 'saiba', 'veja', 'leia'].includes(token));
    if ((areaFinanceiraPessoalUrl.has(baseArea20) || areaFinanceiraPessoalUrl.has(singularArea21))
      && !fraseTopicoAntes && !fraseConteudo21
      && !(tokensTodos.length === 2 && tokensTodos[0] === 'faq' && tokensTodos[1] === 'billing')) return true;
    if (['dados', 'dado', 'informacoes', 'informacao'].includes(baseArea20)
      && (anteriorArea20 === 'privacidade'
        || ['bancarios', 'bancarias', 'bancario', 'bancaria', 'pessoais', 'pessoal', 'privados', 'privadas', 'financeiros', 'financeiras'].includes(tokensTodos[indiceArea20 + 1])
        || ['ajuda', 'suporte', 'help', 'support', 'blog', 'portal', 'portais', 'evento', 'eventos'].includes(tokensTodos[0]))) return true;
    if (baseArea20 === 'privacidade'
      && ['dados', 'dado', 'informacoes', 'informacao'].includes(tokensTodos[indiceArea20 + 1])) return true;
    if (baseArea20 === 'documentos'
      && ['ajuda', 'suporte', 'help', 'support', 'portal', 'portais', 'evento', 'eventos'].includes(tokensTodos[0])
      && !['necessarios', 'necessarias'].includes(tokensTodos[indiceArea20 + 1])) return true;
  }
  // Token depois de topico de documento, volta 20: passaporte,
  // cnh, certidao, edital e documento como tema passam sem token
  // depois em cabeca publica, palavra desconhecida depois do tema
  // ou depois da frase segunda via e como verbo bloqueia.
  for (let indiceDoc20 = 0; indiceDoc20 < tokensTodos.length; indiceDoc20 += 1) {
    const baseDoc20 = baseTokenCaminho(tokensTodos[indiceDoc20]);
    if (!documentoTopicoUrl.has(baseDoc20)) continue;
    if (indiceDoc20 >= 1 && !cabecaPublicaTopicoUrl
      && ['passaporte', 'passaportes', 'passport', 'cnh', 'rg', 'cpf', 'cnpj', 'identidade', 'habilitacao', 'certidao', 'certidoes', 'alvara', 'alvaras', 'licenca', 'licencas', 'credenciamento', 'licenciamento', 'renavam', 'matricula', 'escritura', 'hidrometro', 'medidor', 'carteirinha', 'protocolo'].includes(baseDoc20)) return true;
    for (let seguinteDoc20 = indiceDoc20 + 1; seguinteDoc20 < tokensTodos.length; seguinteDoc20 += 1) {
      const tokenSeguinteDoc20 = tokensTodos[seguinteDoc20];
      if (VOCABULARIO_ROTA_PUBLICA.has(tokenSeguinteDoc20)
        || ESTADO_ROTA_SENSIVEL.has(tokenSeguinteDoc20)
        || ['necessarios', 'necessarias', 'necessario', 'necessaria', 'luz', 'agua', 'energia', 'telefone', 'internet', 'gas', 'esgoto', 'celular', 'aluguel', 'condominio', 'empresa', 'empresas', 'renovar', 'abrir', 'criar', 'emitir', 'pagar', 'baixar', 'solicitar', 'consultar', 'segunda', 'via', 'como', 'how', 'de', 'da', 'do', 'das', 'dos', 'e', 'the', 'of', 'conta', 'boleto', 'fatura', 'certidao', 'cnh', 'passaporte', 'documento', 'documentos', 'edital', 'concurso', 'vaga', 'emprego', 'escolar', 'eleitor', 'imobiliario', 'imobiliaria', 'recolhimento', 'anual', 'veiculo', 'imovel', 'convenio', 'saude', 'livro', 'livros', 'artigo', 'pagina', 'curso', 'evento', 'campanha', 'produto', 'servico', 'transparencia', 'ouvidoria', 'infracao', 'cadastral', 'internacao', 'atendimento', 'medico', 'medica', 'clinico', 'hospitalar', 'fiscal', 'geral', 'segura', 'seguro', 'credito', 'debito', 'digital', 'online', 'publico', 'publica', 'comum', 'central', 'empresarial', 'familiar', 'individual', 'coletivo', 'premium', 'basico', 'completo', 'corrente', 'poupanca', 'salario', 'conjunta', 'vida', 'auto', 'residencial'].includes(tokenSeguinteDoc20)
        || /^(?:19|20)\d{2}$/.test(tokenSeguinteDoc20)) continue;
      return true;
    }
  }
  for (let indiceSegmento20 = 0; indiceSegmento20 < segmentos.length - 1; indiceSegmento20 += 1) {
    const tokensSegmento20 = tokensCaminho(segmentos[indiceSegmento20]);
    const fraseTopicoSegmento = (tokensSegmento20[0] === 'segunda' && tokensSegmento20[1] === 'via')
      || (['como', 'how'].includes(tokensSegmento20[0])
        && tokensSegmento20.some((token) => ['renovar', 'abrir', 'criar', 'emitir', 'pagar', 'baixar', 'solicitar', 'consultar', 'encerrar', 'reativar', 'open', 'create', 'renew'].includes(token)));
    if (!fraseTopicoSegmento) continue;
    const seguintesSegmento20 = segmentos.slice(indiceSegmento20 + 1).flatMap(tokensCaminho);
    if (seguintesSegmento20.some((token) => !VOCABULARIO_ROTA_PUBLICA.has(token)
      && !ESTADO_ROTA_SENSIVEL.has(token)
      && !['necessarios', 'necessarias', 'luz', 'agua', 'energia', 'telefone', 'internet', 'empresa', 'de', 'da', 'do', 'e'].includes(token)
      && !/^(?:19|20)\d{2}$/.test(token))) return true;
  }
  // Token depois de topico, volta 18: palavra desconhecida depois
  // de topico, area, restrito, forte ou cabeca topico publico
  // investidores e sustentabilidade e token e bloqueia sempre,
  // banana e abc123 incluidos, em qualquer cabeca. Seguinte em
  // vocabulario publico, estado, ano, conector ou outro topico
  // continua pagina de conteudo sem token.
  for (let indice = 0; indice < tokensTodos.length && segmentos.length >= 2; indice += 1) {
    const base = baseTokenCaminho(tokensTodos[indice]);
    const ehTopico = CONCEITOS_AREA_URL.has(base) || CONCEITOS_TOPICO_URL.has(base)
      || tokenRestritoCaminho(tokensTodos[indice]) || tokenSensivelCaminho(tokensTodos[indice])
      || ['investidores', 'investidor', 'sustentabilidade'].includes(base);
    if (!ehTopico) continue;
    for (let seguinte = indice + 1; seguinte < tokensTodos.length; seguinte += 1) {
      const tokenSeguinte = tokensTodos[seguinte];
      const baseSeguinte = baseTokenCaminho(tokenSeguinte);
      if (VOCABULARIO_ROTA_PUBLICA.has(tokenSeguinte) || ESTADO_ROTA_SENSIVEL.has(tokenSeguinte)
        || ['total', 'totais', 'ativo', 'ativa', 'ativos', 'ativas', 'digital', 'digitais', 'mensal', 'mensais', 'anual', 'anuais', 'semanal', 'diario', 'diaria', 'novo', 'nova', 'novos', 'novas', 'recente', 'recentes', 'geral', 'gerais', 'publico', 'publica', 'empresarial', 'familiar', 'individual', 'coletivo', 'premium', 'basico', 'completo', 'corrente', 'poupanca', 'salario'].includes(tokenSeguinte)
        || /^(?:19|20)\d{2}$/.test(tokenSeguinte)
        || ['de', 'da', 'do', 'das', 'dos', 'e', 'the', 'of', 'como', 'how', 'necessarios', 'necessarias', 'necessario', 'necessaria', 'luz', 'agua', 'energia', 'telefone', 'internet', 'gas', 'esgoto', 'celular', 'aluguel', 'condominio', 'empresa', 'empresas', 'renovar', 'abrir', 'criar', 'emitir', 'pagar', 'baixar', 'solicitar', 'consultar', 'segunda', 'via', 'certidao', 'cnh', 'passaporte', 'edital', 'concurso', 'vaga', 'emprego'].includes(tokenSeguinte)
        || CONCEITOS_AREA_URL.has(baseSeguinte) || CONCEITOS_TOPICO_URL.has(baseSeguinte)
        || tokenRestritoCaminho(tokenSeguinte) || tokenSensivelCaminho(tokenSeguinte)
        || areaPrivadaForteUrl.has(baseSeguinte)) continue;
      return true;
    }
    break;
  }
  if (!sequenciaExata) {
    for (let indice = 1; indice < itens.length; indice += 1) {
      const { token, posicao } = itens[indice];
      const anterior = tokensTodos[indice - 1];
      const cabeca = tokensTodos[0];
      const composto = posicao > 0;
      const forte = tokenSensivelCaminho(token);
      const area = CONCEITOS_AREA_URL.has(baseTokenCaminho(token));
      const topico = CONCEITOS_TOPICO_URL.has(baseTokenCaminho(token));
      const restrito = tokenRestritoCaminho(token);
      if (!forte && !area && !topico && !restrito) continue;
      if (opcoes.somenteForte && !forte && !area) continue;
      // Par publico comercial com e ou barra, volta 14:
      // precos-e-planos, planos-e-precos, precos/planos e
      // precos/assinatura sao pagina publica de preco.
      if (parPublicoComercial(anterior, token)
        || (anterior === 'e' && parPublicoComercial(tokensTodos[indice - 2], token))) continue;
      // Metodo de pagamento publico depois de payments, como
      // payments/pix, payments/cartao e payments/boleto, ja era
      // excecao provada e continua. Loja/pix e area e bloqueia.
      if (['payments', 'payment', 'pagamentos', 'pagamento'].includes(anterior)
        && ['pix', 'cartao', 'card', 'boleto'].includes(token)) continue;
      if (composto) {
        // Slug de conteudo como pagar documento, volta 18:
        // ajuda/como-pagar-boleto, ajuda/como-emitir-fatura e
        // guia/pagar-boleto sao pagina de conteudo com documento
        // como tema, sem token depois. Composto sem como e verbo
        // de conteudo, como loja-fatura e noticiasCadastro,
        // continua bloqueando abaixo.
        const tokensSegmentoAtual = itens
          .filter((item) => item.indiceSegmento === itens[indice].indiceSegmento)
          .map((item) => item.token);
        const posicaoNoSegmento = itens[indice].posicao;
        const antesNoSegmento = tokensSegmentoAtual.slice(0, posicaoNoSegmento);
        const verboConteudo = ['pagar', 'pay', 'emitir', 'issue', 'gerar', 'baixar', 'download', 'consultar', 'solicitar', 'imprimir', 'enviar', 'cancelar', 'trocar', 'abrir', 'criar', 'encerrar', 'reativar', 'open', 'create', 'funciona', 'funcionam', 'fazer', 'usar', 'ativar', 'configurar', 'proteger', 'evitar', 'recuperar', 'redefinir'];
        // Segunda via e como abrir, volta 19: ajuda segunda via
        // boleto e guia como abrir conta sao topico publico sem
        // token depois, token depois bloqueia no laco de topico.
        if ((cabecaInformativaUrl(tokensTodos) || ['portal', 'portais', 'evento', 'eventos'].includes(cabeca))
          && antesNoSegmento.join(' ') === 'segunda via') continue;
        if (cabecaInformativaUrl(tokensTodos)
          && (antesNoSegmento.some((item) => ['como', 'how'].includes(item))
            && antesNoSegmento.some((item) => verboConteudo.includes(item))
            || (posicaoNoSegmento >= 1 && verboConteudo.includes(antesNoSegmento[0])))) continue;
        // Frase de conteudo com sensivel no fim, volta 21: blog
        // historia do pix, blog dicas de senha e guia como
        // funciona boleto sao tema publico sem token depois do
        // sensivel. Blog saldo e guia carteira, segmento nu de
        // area, continuam bloqueando acima e abaixo.
        if ((cabecaInformativaUrl(tokensTodos) || ['portal', 'portais', 'blog', 'noticias', 'artigo', 'artigos'].includes(cabeca))
          && !['admin', 'painel', 'dashboard', 'private', 'privado', 'privada', 'privados', 'portal', 'portais', 'restrita', 'restrito', 'restritas', 'restritos'].includes(baseTokenCaminho(token))
          && tokensSegmentoAtual.slice(posicaoNoSegmento + 1).every((item) => VOCABULARIO_ROTA_PUBLICA.has(item)
            || ESTADO_ROTA_SENSIVEL.has(item)
            || ['fiscal', 'geral', 'segura', 'seguro', 'credito', 'debito', 'digital', 'online', 'publico', 'publica', 'comum', 'central', 'empresarial', 'familiar', 'individual', 'coletivo', 'premium', 'basico', 'completo', 'corrente', 'poupanca', 'salario', 'conjunta', 'saude', 'vida', 'auto', 'residencial', 'de', 'da', 'do', 'das', 'dos', 'e'].includes(item))
          && antesNoSegmento.some((item) => ['historia', 'historias', 'dicas', 'dica', 'como', 'funciona', 'funcionam', 'entenda', 'aprenda', 'tudo', 'sobre', 'guia', 'manual', 'tutorial', 'conheca', 'descubra', 'saiba', 'veja', 'leia', 'cartilha', 'palestra', 'seminario', 'workshop', 'imersao', 'bootcamp', 'masterclass'].includes(item))) continue;
        // Composto com cabeca conhecida, volta 14: loja-fatura,
        // blogDocumento e noticiasCadastro bloqueiam. Nome de
        // campo comum com conceito depois de palavra fora do
        // vocabulario de rota, como peca_proposta, nao e rota.
        const cabecaConhecida = VOCABULARIO_URL_PROVADO.has(cabeca)
          || VOCABULARIO_URL_PROVADO.has(anterior)
          || cabecaInformativaUrl(tokensTodos)
          || ['admin', 'painel', 'dashboard', 'private', 'privado', 'privada'].includes(baseTokenCaminho(token))
          || forte;
        if (cabecaConhecida) return true;
        continue;
      }
      // Cabeca informativa com topico, area ou forte como tema da
      // pagina de conteudo passa, sem token depois do tema. O
      // token depois do tema e julgado como valor no laco abaixo.
      if (cabecaInformativaUrl(tokensTodos)
        && !['admin', 'painel', 'dashboard', 'private', 'privado', 'privada', 'privados', 'portal', 'portais', 'restrita', 'restrito', 'restritas', 'restritos'].includes(baseTokenCaminho(token))) continue;
      // Cabeca publica com documento como tema, volta 19: portal
      // boleto e eventos boleto passam sem token depois, token
      // depois bloqueia no laco de token depois de topico. Conta,
      // perfil, admin e financeiro depois de portal continuam
      // area privada e nao entram aqui.
      if (anterior === 'via' && tokensTodos[indice - 2] === 'segunda'
        && (cabecaInformativaUrl(tokensTodos) || ['portal', 'portais', 'evento', 'eventos'].includes(cabeca))) continue;
      if (['portal', 'portais', 'evento', 'eventos', 'events'].includes(cabeca)
        && ['boleto', 'boletos', 'fatura', 'faturas', 'extrato', 'extratos', 'recibo', 'recibos', 'comprovante', 'comprovantes', 'invoice', 'invoices', 'statement', 'statements', 'receipt', 'receipts'].includes(baseTokenCaminho(token))) continue;
      // Cadastro publico de curso, evento, campanha, landing,
      // webinar, workshop, treinamento e mentoria passa.
      if (CABECAS_EVENTO_URL.has(cabeca)
        && ['cadastro', 'register', 'assinatura', 'subscription', 'plano', 'planos', 'plan', 'plans'].includes(token)) continue;
      // Plano e assinatura publicos depois de cabeca comercial
      // de oferta, como loja/plano, produtos/planos e
      // servicos/assinatura, passam sem token depois.
      if (['loja', 'lojas', 'shop', 'store', 'produto', 'produtos', 'product', 'products', 'servico', 'servicos', 'service', 'services', 'site', 'sites', 'precos', 'preco', 'pricing', 'prices', 'catalogo', 'ofertas', 'oferta'].includes(cabeca)
        && ['plano', 'planos', 'plan', 'plans', 'assinatura', 'assinaturas', 'subscription', 'subscriptions'].includes(token)) continue;
      return true;
    }
  }
  for (let indice = 0; indice < tokensTodos.length; indice += 1) {
    const token = tokensTodos[indice];
    const parSensivel = (token === 'magic' && tokensTodos[indice + 1] === 'link')
      || (token === 'sign' && tokensTodos[indice + 1] === 'in')
      || (token === 'set' && tokensTodos[indice + 1] === 'up');
    const forte = parSensivel || tokenSensivelCaminho(token);
    const restrito = !forte && !opcoes.somenteForte && tokenRestritoCaminho(token);
    if (!forte && !restrito) continue;
    if (forte && indice > 0) {
      const anterior = tokensTodos[indice - 1];
      const anteriorProvado = VOCABULARIO_ROTA_PUBLICA.has(anterior)
        || CABECAS_INFORMATIVAS_URL.has(anterior)
        || SEGMENTOS_CAMINHO_SENSIVEL.has(anterior)
        || SEGMENTOS_ROTA_RESTRITA.has(anterior)
        || ['link', 'in', 'up', 'frase', 'frases', 'chave', 'chaves', 'backup', 'recovery', 'public', 'private', 'credencial', 'credenciais', 'cabecalho', 'header'].includes(anterior);
      if (!anteriorProvado) return true;
    }
    const inicioSeguintes = indice + (parSensivel ? 2 : 1);
    const seguintes = tokensTodos.slice(inicioSeguintes);
    if (!seguintes.length) continue;
    if (forte) {
      const chaveRota = parSensivel
        ? (token === 'set' ? 'setup' : `${token}-${tokensTodos[indice + 1]}`)
        : baseTokenCaminho(token);
      const publicas = ROTAS_PUBLICAS_EXATAS[chaveRota] || [];
      if (publicas.includes(seguintes.join('-'))) continue;
      if (seguintes.length === 1 && ESTADO_ROTA_SENSIVEL.has(seguintes[0])) continue;
      // Forte como tema de pagina informativa sem valor depois,
      // como faq/login e ajuda/reset, ja passou acima. Token
      // depois do tema forte e valor e bloqueia aqui.
      return true;
    }
    // Portal com documento como tema, volta 19, na segunda
    // passagem: portal boleto sem token depois passa, portal
    // boleto banana ja bloqueou como token depois de topico.
    if (['portal', 'portais'].includes(baseTokenCaminho(token))
      && seguintes.length === 1
      && ['boleto', 'boletos', 'fatura', 'faturas', 'extrato', 'extratos', 'recibo', 'recibos', 'comprovante', 'comprovantes', 'invoice', 'invoices', 'statement', 'statements', 'receipt', 'receipts'].includes(baseTokenCaminho(seguintes[0]))) continue;
    if ((cabecaInformativaUrl(tokensTodos) || ['portal', 'portais', 'blog', 'noticias', 'artigo', 'artigos'].includes(tokensTodos[0]))
      && tokensTodos.some((item) => ['historia', 'historias', 'dicas', 'dica', 'como', 'funciona', 'funcionam', 'entenda', 'aprenda', 'tudo', 'sobre', 'guia', 'manual', 'tutorial', 'conheca', 'descubra', 'saiba', 'veja', 'leia', 'cartilha', 'palestra', 'seminario', 'workshop', 'imersao', 'bootcamp', 'masterclass'].includes(item))
      && seguintes.every((item) => VOCABULARIO_ROTA_PUBLICA.has(item) || ESTADO_ROTA_SENSIVEL.has(item)
        || ['fiscal', 'geral', 'segura', 'seguro', 'credito', 'debito', 'digital', 'online', 'publico', 'publica', 'comum', 'central', 'empresarial', 'familiar', 'individual', 'coletivo', 'premium', 'basico', 'completo', 'corrente', 'poupanca', 'salario', 'conjunta', 'saude', 'vida', 'auto', 'residencial', 'de', 'da', 'do', 'das', 'dos', 'e'].includes(item))) continue;
    if (seguintes.some((item) => tokenRestritoCaminho(item)
      && !(['payments', 'payment', 'pagamentos', 'pagamento'].includes(token)
        && ['pix', 'cartao', 'card', 'boleto'].includes(item))
      && !parPublicoComercial(token, item))) return true;
    if (seguintes.length <= 4
      && seguintes.every((item) => VOCABULARIO_ROTA_PUBLICA.has(item)
        || ESTADO_ROTA_SENSIVEL.has(item)
        || /^(?:19|20)\d{2}$/.test(item))) continue;
    return true;
  }
  return false;
}
function caminhoTemSensivel(segmentosBrutos) {
  const tokens = (segmentosBrutos || []).flatMap(tokensCaminho);
  return tokens.some((token, indice) => tokenSensivelCaminho(token)
    || tokenRestritoCaminho(token)
    || (token === 'magic' && tokens[indice + 1] === 'link')
    || (token === 'sign' && tokens[indice + 1] === 'in')
    || (token === 'set' && tokens[indice + 1] === 'up'));
}
function caminhoTemForte(segmentosBrutos) {
  const tokens = (segmentosBrutos || []).flatMap(tokensCaminho);
  return tokens.some((token, indice) => tokenSensivelCaminho(token)
    || (token === 'magic' && tokens[indice + 1] === 'link')
    || (token === 'sign' && tokens[indice + 1] === 'in')
    || (token === 'set' && tokens[indice + 1] === 'up'));
}
function rotaPublicaProvada(segmentosBrutos) {
  const tokens = (segmentosBrutos || []).flatMap(tokensCaminho);
  if (!caminhoTemSensivel(segmentosBrutos)) return false;
  if (caminhoSensivelComToken(segmentosBrutos)) return false;
  return tokens.length >= 2;
}
function hostSensivel(host) {
  return String(host || '').toLowerCase().split('.')
    .some((rotulo) => tokensCaminho(rotulo).some((token) => tokenSensivelCaminho(token)));
}
function indiceRegistravelHost(host) {
  const rotulos = String(host || '').toLowerCase().split('.');
  const sufixoComposto = rotulos.length >= 3
    && ['com', 'net', 'org', 'gov', 'edu', 'mil', 'art', 'blog', 'flog', 'nom', 'pro', 'srv', 'emp', 'psi', 'med', 'adv', 'arq', 'eng', 'eti', 'far', 'fm', 'ggf', 'ind', 'inf', 'jor', 'lel', 'mat', 'mus', 'not', 'ntr', 'odo', 'ppg', 'psc', 'qsl', 'rec', 'slg', 'tmp', 'trd', 'tur', 'tv', 'vet', 'vlog', 'zlg'].includes(rotulos.at(-2))
    && /^[a-z]{2}$/.test(rotulos.at(-1));
  return sufixoComposto ? rotulos.length - 3 : rotulos.length - 2;
}

function urlLimpaProvada(tokenBruto) {
  let token = String(tokenBruto || '').trim().replace(/^[([{<"']+|[)\]}>"',;:!?]+$/g, '');
  if (!token) return false;
  if (token.includes(';')) return false;
  // Email em texto livre bloqueia sempre, mailto incluido. So campo
  // email provado sem contexto irmao passa, fora da URL.
  if (/^(?:mailto|tel):/i.test(token)) return false;
  let resto = token;
  const esquema = resto.match(/^([a-z][a-z0-9+.-]*):\/\/(.+)$/i);
  if (esquema) {
    if (!['http', 'https', 'ftp', 'ws', 'wss', 'redis', 'kafka'].includes(esquema[1].toLowerCase())) return false;
    resto = esquema[2];
  } else if (resto.startsWith('//')) {
    resto = resto.slice(2);
  } else if (/^[a-z][a-z0-9+.-]*:/i.test(resto)) {
    return false;
  }
  const corte = resto.search(/[/?#]/);
  const autoridade = corte === -1 ? resto : resto.slice(0, corte);
  const caminhoQueryFragmento = corte === -1 ? '' : resto.slice(corte);
  let hostPorta = autoridade;
  let usuarioUrl = null;
  if (autoridade.includes('@')) {
    const arroba = autoridade.lastIndexOf('@');
    const usuario = autoridade.slice(0, arroba);
    usuarioUrl = usuario;
    hostPorta = autoridade.slice(arroba + 1);
    if (!usuario || usuario.length > 64) return false;
    if (!usuario.split('.').every((parte) => segmentoUrlProvado(parte, 'usuario'))) return false;
    // Usuario palavra antes de rota comum bloqueia, volta 6: so
    // usuario provado de papel conhecido passa, palavra, token e
    // nome solto sao credencial plausivel em userinfo.
    const usuarioProvado = new Set((
      'usuario user admin administrador suporte ajuda help contato cliente conta portal equipe time team visitante guest demo teste test sistema root webmaster postmaster noreply no reply info comercial vendas atendimento financeiro'
    ).split(' '));
    if (!usuario.toLowerCase().split(/[-_.]+/).filter(Boolean)
      .every((parte) => usuarioProvado.has(parte))) return false;
  }
  const porta = hostPorta.match(/^(.+):(\d{2,5})$/);
  const host = (porta ? porta[1] : hostPorta).toLowerCase();
  if (hostPorta.includes(':') && !porta) return false;
  if (!hostProvado(host)) return false;
  // Subdominio palavra antes de rota comum bloqueia, volta 6: so
  // subdominio provado de servico conhecido passa, palavra, token,
  // senha e nome solto sao codigo plausivel antes do dominio.
  const rotulosTodos = host.split('.');
  const subdominiosTodos = rotulosTodos.slice(0, Math.max(0, indiceRegistravelHost(host)));
  const subdominioProvado = new Set((
    'www app api portal login auth conta cliente clientes admin painel dashboard secure seguro web mobile suporte ajuda loja blog shop store mail cdn static assets dev staging prod teste test demo sandbox vendas marketing comercial atendimento financeiro produto produtos servico servicos conteudo media arquivo arquivos dados metricas relatorio relatorios sistema interno externo publico privado parceiro parceiros afiliado afiliados campanha campanhas landing pagina paginas site sites online digital central hub gateway checkout pagamento pagamentos pedido pedidos assinatura assinaturas perfil usuario usuarios account profile customer user order orders blob core windows azure google meta facebook instagram youtube whatsapp'
  ).split(' '));
  if (subdominiosTodos.some((rotulo) => !rotulo.toLowerCase().split(/[-_]+/).filter(Boolean)
    .every((parte) => subdominioProvado.has(parte)))) return false;
  let caminho = caminhoQueryFragmento;
  let query = null;
  let fragmento = null;
  const hash = caminho.indexOf('#');
  if (hash !== -1) { fragmento = caminho.slice(hash + 1); caminho = caminho.slice(0, hash); }
  const interrogacao = caminho.indexOf('?');
  if (interrogacao !== -1) { query = caminho.slice(interrogacao + 1); caminho = caminho.slice(0, interrogacao); }
  const segmentosCaminho = caminho.split('/').filter(Boolean);
  if (caminhoSensivelComToken(segmentosCaminho)) return false;
  // Usuario ou subdominio com palavra antes de rota sensivel forte e
  // token plausivel, volta 5: palavra@host/reset e
  // palavra.host/reset bloqueiam. Subdominio publico provado passa.
  if (caminhoTemForte(segmentosCaminho)) {
    if (usuarioUrl !== null) return false;
    const rotulosHost = host.split('.');
    const subdominios = rotulosHost.slice(0, Math.max(0, indiceRegistravelHost(host)));
    const subdominioPublico = new Set([
      'www', 'app', 'portal', 'login', 'auth', 'conta', 'cliente', 'admin',
      'painel', 'dashboard', 'secure', 'seguro', 'api', 'web', 'mobile',
      'suporte', 'ajuda',
    ]);
    if (subdominios.some((rotulo) => !subdominioPublico.has(rotulo))) return false;
  }
  const caminhoSensivel = caminhoTemSensivel(segmentosCaminho);
  const publicaProvada = rotaPublicaProvada(segmentosCaminho)
    || (hostSensivel(host) && segmentosCaminho.length > 0
      && segmentosCaminho.flatMap(tokensCaminho).every((token) => VOCABULARIO_ROTA_PUBLICA.has(token)));
  const cabecaPublicaUnica = segmentosCaminho.length === 1
    && ['precos', 'preco', 'planos', 'plano', 'assinatura', 'assinaturas', 'faq', 'ajuda', 'suporte', 'blog', 'noticias', 'comunidade', 'forum', 'escola', 'curso', 'cursos', 'knowledge', 'carreiras', 'imprensa', 'vagas'].includes(tokensCaminho(segmentosCaminho[0])[0]);
  if ((caminhoSensivel || hostSensivel(host)) && !publicaProvada && !cabecaPublicaUnica
    && (query !== null || fragmento !== null)) return false;
  if (hostSensivel(host) && segmentosCaminho.length > 0 && !publicaProvada) return false;
  if (caminho) {
    const segmentosCaminho = caminho.split('/').filter(Boolean);
    const cabecaCaminho = tokensCaminho(segmentosCaminho[0] || '')[0] || '';
    const tokensCabecaCaminho = segmentosCaminho.flatMap(tokensCaminho);
    const escopoConteudo = cabecaInformativaUrl(tokensCabecaCaminho)
      || CABECAS_EVENTO_URL.has(cabecaCaminho);
    // Cabeca informativa por conceito, volta 15: tutorial, wiki,
    // documentacao, central de ajuda, manual, guia, faq, ajuda e
    // suporte provam a propria cabeca e o topico depois, sem
    // token de valor. Cabeca comercial com documento de pagamento
    // ja bloqueou em caminhoSensivelComToken acima.
    const segmentoOk = (segmento, indice) => segmentoCaminhoProvado(segmento)
      || (escopoConteudo
        && /^[a-z]+(?:-[a-z]+)*(?:-(?:19|20)\d{2})?$/i.test(segmento));
    if (!segmentosCaminho.every(segmentoOk)) return false;
  }
  if (query !== null) {
    if (!query) return false;
    for (const par of query.split('&')) {
      const igual = par.indexOf('=');
      if (igual < 1) return false;
      const nome = par.slice(0, igual).toLowerCase();
      const valor = par.slice(igual + 1);
      if (!PARAMETROS_QUERY_PROVADOS.has(nome)) return false;
      // Query publica por conceito, volta 16: plano mensal, tema
      // boleto e topico comum passam sem token sensivel. Valor
      // desconhecido, abc123 e cabeca forte de credencial na query
      // bloqueiam a URL inteira.
      if (['plano', 'plan', 'tema', 'theme', 'topico', 'topic', 'assunto', 'subject', 'periodo', 'period', 'categoria', 'category', 'busca', 'search', 'q', 'query'].includes(nome)
        && tokensCaminho(valor).some((token) => tokenSensivelForteUrl(token))) return false;
      if (!segmentoUrlProvado(valor, 'query')) return false;
    }
  }
  if (fragmento !== null) {
    if (!fragmento) return false;
    const partes = fragmento.replace(/^\//, '').split('/');
    if (caminhoSensivelComToken(partes)) return false;
    // Fragmento sensivel, volta 18: ajuda#senha, loja#boleto e
    // biblioteca#fatura sao cabeca sensivel e documento
    // financeiro em fragmento e bloqueiam. Fragmento publico
    // comum, como pagina#precos e pagina#ajuda, continua passando.
    const tokensFragmentoSensivel = partes.flatMap(tokensCaminho);
    // Fragmento com area privada, volta 19: pagina conta, perfil,
    // configuracoes, financeiro, administracao, meus dados e
    // dados pessoais bloqueiam igual a caminho. Fragmento publico
    // comum, como pagina precos e pagina sobre, continua passando.
    const fragmentoSemConector = tokensFragmentoSensivel.filter((token) => !['de', 'da', 'do', 'das', 'dos', 'e', 'the', 'of'].includes(token));
    for (let indiceFrag = 0; indiceFrag + 1 < fragmentoSemConector.length; indiceFrag += 1) {
      const parFrag = `${fragmentoSemConector[indiceFrag]} ${fragmentoSemConector[indiceFrag + 1]}`;
      if (['meus dados', 'dados pessoais', 'minha conta', 'meu perfil', 'my account', 'personal data'].includes(parFrag)) return false;
    }
    if (tokensFragmentoSensivel.some((token) => tokenSensivelCaminho(token)
      || tokenSensivelForteUrl(token)
      || CONCEITOS_AREA_URL.has(baseTokenCaminho(token))
      || CONCEITOS_TOPICO_URL.has(baseTokenCaminho(token))
      || ['configuracoes', 'configuracao', 'settings', 'administracao', 'financeiro', 'financeira', 'finance', 'backoffice', 'intranet', 'console', 'workspace', 'preferences', 'preferencias', 'dados', 'dado', 'bancarios', 'bancarias', 'carteira', 'carteiras', 'wallet', 'wallets', 'saldo', 'saldos', 'billing', 'faturamento', 'pagamentos', 'invoices', 'faturas', 'boletos', 'extratos', 'recibos', 'comprovantes', 'cartoes', 'assinaturas', 'pedidos', 'contas', 'perfis', 'usuarios', 'clientes', 'holerite', 'payroll', 'fgts', 'inss', 'irpf', 'privacy', 'privacidade', 'security', 'seguranca', 'notifications', 'notificacoes', 'notificacao', 'ajustes', 'conta', 'account', 'perfil', 'profile', 'data', 'pagamento', 'payment', 'admin', 'dashboard', 'painel', 'cartao', 'card', 'documento', 'documentos', 'fatura', 'boleto', 'extrato', 'assinatura', 'subscription', 'plano', 'plan', 'usuario', 'user', 'cliente', 'customer', 'pedido', 'order', 'compra', 'purchase', 'venda', 'sale', 'balance', 'beneficio', 'benefit', 'custody', 'custodia', 'prontuario', 'ficha', 'guia', 'internacao', 'subscriber', 'assinante', 'policyholder', 'guarantor', 'beneficiary', 'beneficiario', 'titular', 'fiador'].includes(baseTokenCaminho(token)))) return false;
    // Fragmento depois de rota sensivel ou restrita so em ancora
    // publica provada, volta 5: login/ajuda#palavra bloqueia,
    // login/ajuda#ajuda e pagina#precos passam.
    if (caminhoTemSensivel(segmentosCaminho) || hostSensivel(host)) {
      const ancoraPublica = new Set([
        'ajuda', 'help', 'suporte', 'support', 'inicio', 'home', 'precos',
        'contato', 'equipe', 'portal', 'produto', 'produtos',
      ]);
      const tokensFragmento = partes.flatMap(tokensCaminho);
      if (!(tokensFragmento.length === 1 && ancoraPublica.has(tokensFragmento[0]))) return false;
    }
    if (!partes.every((parte) => segmentoUrlProvado(parte, 'fragmento'))) return false;
  }
  return true;
}

function tokenPareceUrl(token) {
  return /^[a-z][a-z0-9+.-]*:\/\//i.test(token)
    || token.startsWith('//')
    || /^www\./i.test(token)
    || /^(?:mailto|tel):/i.test(token)
    || /^[a-z0-9-]+(?:\.[a-z0-9-]+)+(?:[/?#]|$)/i.test(token)
      && /\.(?:com|com\.br|net|org|io|app|dev|site|online|store|br|co|me|info|biz|exemplo)(?:[/?#:]|$)/i.test(token);
}

function contemUrlNaoProvada(texto) {
  const tokens = texto.split(/[\s<>"']+/).filter(Boolean);
  for (const tokenBruto of tokens) {
    const token = tokenBruto.replace(/^[([{]+|[)\]}>,;:!?]+$/g, '');
    if (tokenPareceUrl(token) && !urlLimpaProvada(token)) return true;
    if (tokenPareceUrl(token)) continue;
    // Caminho solto, como /reset/zebra9 e /login/senha1, segue a mesma
    // gramatica de segmento da URL inteira.
    if (/^\/(?!\/)/.test(token)) {
      const semQuery = token.split(/[?#]/)[0];
      if (!semQuery.split('/').every((parte) => segmentoUrlProvado(parte, 'caminho'))) return true;
    }
    // Normalizacao cola espaco antes da barra: registro/reset/zebra9
    // continua caminho com codigo curto desconhecido.
    if (token.includes('/')) {
      const segmentos = token.split(/[?#]/)[0].split('/').filter(Boolean);
      if (caminhoSensivelComToken(segmentos)) return true;
      if (segmentos.length >= 2 && segmentos.some((parte) => !segmentoUrlProvado(parte, 'caminho')
        && /[a-z]/i.test(parte) && /\d/.test(parte))) return true;
    }
    // Segmento sensivel forte com token colado por hifen ou sublinhado,
    // como reset-palavra e login-campanha9, segue a mesma regra do
    // caminho. Rota restrita colada, como conta-corrente e
    // cliente-novo, e slug comum e nao entra aqui, volta 5.
    if (caminhoSensivelComToken([token.split(/[?#]/)[0]], { somenteForte: true })) return true;
    // Fragmento depois de caminho solto sensivel ou restrito so em
    // ancora publica provada: login/ajuda#palavra bloqueia solto igual
    // a URL inteira, volta 5.
    if (token.includes('#')) {
      const caminhoSolto = token.split('#')[0].split('?')[0];
      const segmentosSolto = caminhoSolto.split('/').filter(Boolean);
      if (segmentosSolto.length && caminhoTemSensivel(segmentosSolto)) {
        const fragmentoSolto = token.slice(token.indexOf('#') + 1).split('?')[0]
          .replace(/[.,;:!?)\]}>"']+$/, '');
        const ancoraPublica = new Set([
          'ajuda', 'help', 'suporte', 'support', 'inicio', 'home', 'precos',
          'contato', 'equipe', 'portal', 'produto', 'produtos',
        ]);
        if (!ancoraPublica.has(fragmentoSolto.toLowerCase())) return true;
      }
    }
    // Arroba sem forma exata de email, como zebra9@host, e codigo ou
    // usuario de URL fora da forma provada.
    if (/^[a-z0-9._%+-]+@[a-z0-9.-]+$/i.test(token) && !emailLimpo(token)) return true;
    // Atribuicao de parametro provado fora de URL, como
    // utm_source=zebra9, segue a gramatica de query. Google e
    // BlackFriday2026 passam, codigo desconhecido bloqueia.
    const atribuicao = token.match(/^([a-z][a-z0-9_]*)=([^&;]+)$/i);
    if (atribuicao && PARAMETROS_QUERY_PROVADOS.has(atribuicao[1].toLowerCase())) {
      const valor = atribuicao[2].replace(/[.,;:!?)\]}>"']+$/, '');
      if (!segmentoUrlProvado(valor, 'query')) return true;
    }
    // Query ou fragmento solto fora de URL limpa: so parametro provado
    // com valor em vocabulario provado e fragmento de secao provada.
    if (/[?#]/.test(token)) {
      const trecho = token.slice(token.search(/[?#]/) + 1);
      if (!trecho.includes('=')) {
        if (token.includes('#') && caminhoSensivelComToken(trecho.replace(/^\//, '').split('/'))) return true;
        if (token.includes('#')
          && !trecho.replace(/^\//, '').split('/').every((parte) => segmentoUrlProvado(parte.replace(/[.,;:!?)\]}>"']+$/, ''), 'fragmento'))) return true;
        if (token.includes('?') && !segmentoUrlProvado(trecho.replace(/[.,;:!?)\]}>"']+$/, ''), 'query')) return true;
      } else {
        for (const par of trecho.split(/[&;]/)) {
          const igual = par.indexOf('=');
          if (igual < 1) continue;
          const nome = par.slice(0, igual).toLowerCase();
          const valor = par.slice(igual + 1).replace(/[.,;:!?)\]}>"']+$/, '');
          if (!PARAMETROS_QUERY_PROVADOS.has(nome)) return true;
          if (!segmentoUrlProvado(valor, 'query')) return true;
        }
      }
    }
  }
  return false;
}

// Grupos estruturais de segredo, volta 10 e 11: cabeca e qualificador
// em qualquer ordem, plural, colado e camelCase sao a mesma familia.
// Links e acessos no plural, uso unico e uso temporario, backup word
// no singular e carteira frase entram pela mesma regra de par, nao por
// frase solta da lista.
const GRUPOS_ESTRUTURAIS_SEGREDO = [
  [
    'link links url urls endereco enderecos address acesso acessos'.split(' '),
    'acesso acessos recuperacao recuperacoes redefinicao redefinicoes convite convites ativacao ativacoes temporario temporaria temporarios temporarias unico unica unicos unicas secreto secreta secretos secretas privado privada privados privadas magico magica magicos magicas reset resets login logins access recovery invitation invitations activation activations temporary invite invites confirmacao confirmacoes verificacao verificacoes confirmation confirmations verification verifications magic signin signup onetime auth senha senhas password passwords recuperar redefinir ativar convidar confirmar verificar forgot redeem claim onboard onboarding setup callback oauth sso exclusivo exclusiva exclusivos exclusivas single descartavel descartaveis efemero efemera efemeros efemeras provisorio provisoria provisorios provisorias passageiro passageira passageiros passageiras disposable ephemeral provisional perecivel pereciveis volatil volateis transitorio transitoria transitorios transitorias momentaneo momentanea momentaneos momentaneas fugaz fugazes expiravel expiraveis fugidio fugidia fugidios fugidias interino interina interinos interinas expiring shortlived timelimited limitedtime curtaduracao validadecurta validadelimitada transient momentary fleeting perishable volatile transiente transientes'.split(' '),
  ],
  [
    'dados dado informacoes informacao detalhes detalhe details detail info information numero numeros number numbers'.split(' '),
    'conta contas banco bancos cartao cartoes pagamento pagamentos login logins sessao sessoes account accounts bank banks card cards payment payments session sessions bancario bancarios bancaria bancarias acesso acessos access credencial credenciais credential credentials senha senhas password passwords cobranca cobrancas checkout checkouts billing faturamento boleto boletos extrato extratos recibo recibos comprovante comprovantes receipt receipts statement statements saldo saldos credito creditos vault vaults cofre cofres signin signins signup signups fatura faturas invoice invoices'.split(' '),
  ],
  [
    'recovery backup seed seeds mnemonic mnemonics wallet carteira carteiras semente sementes recuperacao recuperacoes'.split(' '),
    'words word palavras palavra frase frases phrase phrases'.split(' '),
  ],
  [
    'digital digitais private privado privada privados privadas signing encryption assinatura assinaturas criptografia'.split(' '),
    'certificate certificates certificado certificados'.split(' '),
  ],
  [
    'header headers cabecalho cabecalhos'.split(' '),
    'autorizacao autorizacoes authorization authorizations auth'.split(' '),
  ],
  [
    'identificador identificadores identifier identifiers id ids'.split(' '),
    'login logins sessao sessoes session sessions'.split(' '),
  ],
  [
    'uso use'.split(' '),
    'unico unica unicos unicas temporario temporaria temporarios temporarias exclusivo exclusiva exclusivos exclusivas single temporary onetime'.split(' '),
  ],
];
const VOCABULARIO_ESTRUTURAL_COLADO = new Set([
  ...GRUPOS_ESTRUTURAIS_SEGREDO.flatMap(([ladoA, ladoB]) => [...ladoA, ...ladoB]),
  'de', 'do', 'da', 'dos', 'das', 'sign', 'in', 'up', 'one', 'time', 'uso', 'use', 'curta', 'duracao', 'validade', 'limitada', 'short', 'lived', 'limited',
]);
// Colado sem separador, volta 11: linktemporario, urlprivada,
// dadospagamento, paymentdetails e recoverywords segmentam no
// vocabulario estrutural provado. Palavra fora dele nao segmenta.
function segmentarColadoEstrutural(parte) {
  const texto = String(parte || '');
  if (['suspended', 'archived', 'inactive', 'blocked', 'closed', 'locked', 'unlocked', 'verified', 'rejected', 'denied', 'completed', 'processing', 'waiting', 'terminated', 'revoked', 'returned', 'delivered', 'shipped', 'received', 'created', 'updated', 'removed', 'deleted', 'pending', 'approved', 'invalid', 'renewed', 'issued', 'registered', 'overdue', 'frozen', 'available', 'unavailable', 'enabled', 'disabled', 'damaged', 'contato', 'contatos', 'campo', 'campos', 'largura', 'margem', 'container', 'tokenizacao', 'balanceamento', 'retorno', 'provado', 'provada', 'tokens', 'links', 'acessos', 'sessoes', 'contas', 'cartoes', 'documentos', 'alerta', 'alertas', 'fila', 'filas', 'dono', 'dona', 'ocorrencias', 'ocorrencia', 'aprovacao', 'aprovacoes', 'decisao', 'decisoes', 'registro', 'registros', 'sem', 'nenhuma', 'nenhum', 'zero', 'nada', 'tudo', 'ordem', 'com', 'para', 'por', 'sobre', 'entre'].includes(texto)) return [texto];
  if (!texto || VOCABULARIO_ESTRUTURAL_COLADO.has(texto)
    || ['design', 'designer', 'designs', 'linkedin', 'linkagem'].includes(texto)) return [texto];
  // Colado por cabeca, volta 14: linkbreve, urlpublica,
  // acessobreve, brevelink e publicourl segmentam pela posicao da
  // cabeca link, url, endereco ou acesso, sem depender do
  // sinonimo do qualificador. Palavra comum com a mesma inicial,
  // como linkedin, linkagem, acessorio e acessibilidade, nao e
  // cabeca mais qualificador.
  if (!['linkedin', 'linkagem', 'acessorio', 'acessoria', 'acessorios', 'acessibilidade', 'enderecamento', 'design', 'designer', 'designs'].includes(texto)) {
    for (const cabeca of ['enderecos', 'endereco', 'acessos', 'acesso', 'links', 'link', 'urls', 'url', 'address']) {
      if (texto.startsWith(cabeca) && texto.length > cabeca.length + 2) {
        const resto = texto.slice(cabeca.length);
        if (!/(agem|oria|orio|ibilidade|amento)$/.test(resto)) return [cabeca, resto];
      }
      if (texto.endsWith(cabeca) && texto.length > cabeca.length + 2) {
        const resto = texto.slice(0, -cabeca.length);
        if (!/(agem|oria|orio|ibilidade|amento)$/.test(resto)) return [resto, cabeca];
      }
    }
  }
  // Colado por taxonomia, volta 15: boletobanana, checkoutabc123
  // e cobrancabanana segmentam pela cabeca sensivel, complemento
  // benigno colado como checkoutonline nao segmenta.
  if (conceitoSensivelToken(texto)) return [texto];
  for (const cabeca of [...CABECAS_TAXONOMIA_SENSIVEL].sort((a, b) => b.length - a.length)) {
    if (texto.startsWith(cabeca) && texto.length >= cabeca.length + 4) {
      const resto = texto.slice(cabeca.length);
      // Cabeca curta so como token ou segmento provado, volta 17:
      // tax, doc, bic e ted nao sao prefixo de palavra comum
      // longa como taxonomia, documentacao, documentario,
      // bicicletario e tedioso, onde o resto comeca com vogal e
      // forma a raiz da palavra comum. Segmento provado com
      // valor, como taxbanana, docbanana e pixbanana, continua
      // segmentando e bloqueando.
      if (cabeca.length <= 3 && /^[aeiouy]/.test(resto)) continue;
      // Cabeca curta so token ou segmento provado, volta 19:
      // suspensao, piscinao, nitroglicerina, pistola, nitrogenio
      // e pistache sao palavra comum longa com a mesma inicial,
      // nao sus, pis ou nit com valor colado. Resto com morfologia
      // comum longa, pensao, inao, ina, erina, ola, ogenio e ache,
      // nao segmenta. Segmento com valor, como susbanana e
      // pixbanana, continua segmentando e bloqueando.
      if (cabeca.length <= 3 && texto.length >= 7
        && /(?:pensao|pensoes|inao|inoes|erina|erinas|ina|inas|ola|olas|ogenio|ogenios|ache|aches|ensao|essoes|issao|usao|utola|istola)$/.test(resto)) continue;
      if (!complementoBenignoToken(resto)
        && !/^(?:umento|umentos|icleta|icletas|ista|istas|abay|ente|entes|eria|erias|imetro|idermia|udo|uda|pensa|penso|pensas|pensos|peita|peito|peitas|peitos|tentabilidade|tentavel|tentaveis|cina|cinas|cesso|cessos)$/.test(resto)
        && !['expirado', 'expirada', 'cancelado', 'cancelada', 'cancelled', 'canceled', 'expired', 'suspended', 'archived', 'inactive', 'blocked', 'closed', 'locked', 'unlocked', 'verified', 'rejected', 'denied', 'completed', 'processing', 'waiting', 'terminated', 'revoked', 'returned', 'delivered', 'shipped', 'received', 'created', 'updated', 'removed', 'deleted', 'pending', 'approved', 'valid', 'invalid', 'renewed', 'issued', 'registered', 'paid', 'overdue', 'active', 'frozen', 'available', 'unavailable', 'enabled', 'disabled', 'lost', 'stolen', 'damaged'].includes(resto)) {
        return [cabeca, resto];
      }
    }
  }
  const buscar = (resto) => {
    if (!resto) return [];
    if (VOCABULARIO_ESTRUTURAL_COLADO.has(resto)) return [resto];
    for (let corte = resto.length - 2; corte >= 2; corte -= 1) {
      const inicio = resto.slice(0, corte);
      if (!VOCABULARIO_ESTRUTURAL_COLADO.has(inicio)) continue;
      const fim = buscar(resto.slice(corte));
      if (fim) return [inicio, ...fim];
    }
    return null;
  };
  const partes = buscar(texto);
  return partes && partes.length >= 2 ? partes : [texto];
}

function chaveCompacta(chave) {
  return normalizarTexto(chave)
    .replace(/[\u200b-\u200d\ufeff\u2060]/g, '')
    .replace(/[^a-z0-9]/g, '');
}

function partesChave(chave) {
  // CamelCase nao apaga inicial, volta 11: linkTemporario quebra em
  // link e temporario, nao em link e emporario. A quebra de caixa
  // vem antes de baixar a caixa e o separador aceita maiuscula.
  return normalizarConfundiveis(chave)
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[\u200b-\u200d\ufeff\u2060]/g, '')
    .replace(/([a-z0-9])([A-Z])/g, '$1 $2')
    .replace(/([A-Z]+)([A-Z][a-z])/g, '$1 $2')
    .split(/[^a-zA-Z0-9]+/)
    .filter(Boolean)
    .map((parte) => parte.toLowerCase())
    .flatMap(segmentarColadoEstrutural);
}

// Chave estruturada sensivel por morfema, nao por nome exato conhecido:
// authHeader, pwdBanco e databaseUri caem por auth, pwd e uri, e nome
// novo com o mesmo morfema cai igual. Comparacao sem separador cobre
// camelCase, snake_case e kebab-case. Excecao provada libera so o nome
// exato, o valor continua varrido.
function chaveSensivel(chave) {
  const bruta = String(chave || '');
  if (/^(palavra_chave|keyword|keywords|url|pagina|landing_page|landingpage)$/i.test(bruta)) return false;
  // Acento, largura zero e largura cheia nao mudam o nome da chave.
  // Pixel e pixabay sao palavra legitima, nao pix, e saem antes do teste.
  const n = chaveCompacta(bruta).replace(/pixabay/g, '').replace(/pixel/g, '');
  if (['passo', 'proximopasso', 'passou', 'passada', 'passado'].includes(n)) return false;
  const partes = partesChave(bruta);
  // Sessions e metrica comum de Google Analytics, volta 15:
  // sessions, session_count e sessoes com numero nao sao segredo
  // de sessao. Session_id e session_token continuam sensiveis.
  if (partes.some((parte) => ['session', 'sessions', 'sessao', 'sessoes'].includes(parte))
    && partes.every((parte) => ['session', 'sessions', 'sessao', 'sessoes', 'count', 'total', 'totais', 'quantidade', 'numero', 'users', 'usuarios', 'engaged', 'active', 'ativos', 'ativas', 'duration', 'duracao', 'length', 'rate', 'taxa'].includes(parte))) return false;
  if (partes.includes('email')
    && partes.some((parte) => ['chave', 'pix', 'pagamento', 'transferencia', 'deposito', 'destino', 'recebedor', 'favorecido', 'beneficiario', 'beneficiaria', 'credor', 'credora', 'reembolso', 'reembolsar', 'quitar', 'quitacao', 'recebimento', 'identificador', 'ted', 'doc', 'banco', 'conta'].includes(parte))) return true;
  if (partes.includes('codigo')
    && partes.some((parte) => ['temporario', 'temporaria', 'unico', 'unica', 'sms', 'whatsapp', 'pessoal', 'secreto', 'secreta', 'verificacao', 'confirmacao', 'autenticacao', 'acesso', 'seguranca', 'autenticador'].includes(parte))) return true;
  if (partes.some((parte) => ['passcode', '2fa'].includes(parte))) return true;
  const morfemas = new Set([
    'auth', 'pwd', 'uri', 'key', 'material', 'salt', 'seed', 'recovery',
    'verification', 'access', 'acesso', 'vault', 'hmac', 'signing',
    'encryption', 'master', 'private', 'secret', 'token', 'password',
    'passwd', 'passphrase', 'senha', 'segredo', 'credential', 'credencial',
    'authorization', 'cookie', 'session', 'bearer', 'webhook', 'signature',
    'mnemonic', 'connection', 'database', 'certificado', 'assinatura',
    'otp', 'pin', 'mfa', 'totp', 'csrf', 'xsrf', 'jwt', 'jwts', 'ssh', 'dsn', 'sas', 'magic', 'magico', 'magica', 'magicos', 'magicas', 'semente', 'sessao', 'bancario', 'bancarios', 'bancaria', 'bancarias', 'cartao', 'cartoes', 'wallet', 'certificate', 'certificates', 'license', 'licence', 'deploy', 'mnemonics', 'seeds',
    'sig', 'pass', 'chave', 'refresh', 'pix', 'cpf', 'verificador',
    'validador', 'cupom', 'cupons', 'voucher', 'vouchers', 'passe', 'secreta', 'secreto', 'security', 'senhas', 'tokens', 'codigos', 'passwords', 'passkey', 'passkeys', 'codes', 'segredos', 'secrets', 'pins', 'otps', 'keys', 'credenciais', 'credentials', 'autenticacao', 'autenticacoes', 'authentication', 'authentications', 'login', 'cookies',
  ]);
  if (partes.some((parte) => morfemas.has(parte))) return true;
  if (['key', 'sig', 'sas', 'pin', 'otp', 'pins', 'otps', 'keys', 'secrets', 'segredos', 'credenciais', 'credentials', 'autenticacao', 'autenticacoes', 'mfa', 'auth', 'seed', 'dsn', 'csrf', 'xsrf', 'totp', 'pwd', 'pass', 'jwt', 'jwts', 'ssh', 'bearer', 'cookie', 'cookies', 'vault', 'pix', 'dadoslogin', 'dadosdelogin'].includes(n)) return true;
  if (/(senha|password|passwd|passphrase|token|secret|segredo|credential|credencial|authorization|cookie|session|bearer|webhook|signature|sharedaccess|connectionstring|certificado|assinaturadigital|keystore|mnemonic|recoverycode|backupcode|seedphrase|clientid|authcode|authtoken|authkey|verificationcode|codigoacesso|chaveacesso|chavepix|pixkey|pix|acessoapi|apiacesso|apikeys|credenciais|credentials|autenticacao|autenticacoes|segredos|secrets|privatekeys|apikeys|secretkeys|accesskeys|masterkeys|recoverykeys|sessionkeys|signingkeys|encryptionkeys|sshkeys|accesscodes|securitycodes|onetimecodes|dadoslogin|dadosdelogin|cookiesessao|certificadoprivado|certificadosprivados|apisecrets|clientsecrets|recoverycodes|palavrasecreta|palavrasssecretas|magiclink|linkmagico|linkrecuperacao|linkredefinicao|linkconvite|linkativacao|recoveryphrase|mnemonicphrase|backupphrase|frasesemente|palavrasrecuperacao|logindetails|logininfo|informacoeslogin|detalheslogin|privatecertificate|signingcertificate|encryptioncertificate|serviceaccountkey|accountkey|deploykey|licensekey|activationkey|sharedkey|idsessao|identificadorsessao|cabecalhoautorizacao|authorizationheader|dadosbancarios|dadoscartao|walletseed)/.test(n)) return true;
  // Morfema colado sem separador e sem camelCase, como authheader,
  // pwdbanco e databaseuri: prefixo ou sufixo sensivel basta.
  const prefixos = ['auth', 'pwd', 'token', 'secret', 'senha', 'segredo', 'credential', 'credencial', 'cookie', 'session', 'bearer', 'webhook', 'signature', 'mnemonic', 'recovery', 'verification', 'access', 'acesso', 'vault', 'hmac', 'signing', 'encryption', 'master', 'private', 'connection', 'database', 'chave', 'key', 'material', 'salt', 'seed', 'refresh', 'otp', 'pin', 'mfa', 'totp', 'pass', 'magic', 'wallet', 'sessao'];
  const sufixos = ['uri', 'url', 'key', 'material', 'salt', 'seed', 'token', 'secret', 'password', 'passwd', 'passphrase', 'senha', 'segredo', 'credential', 'credencial', 'cookie', 'session', 'bearer', 'webhook', 'signature', 'mnemonic', 'auth', 'pwd', 'header', 'chave', 'recovery', 'verification', 'access', 'acesso', 'vault', 'hmac', 'signing', 'encryption', 'master', 'database', 'connection', 'sessao', 'magico', 'magica', 'semente', 'bancarios', 'bancarias'];
  if (prefixos.some((p) => n.startsWith(p) && n.length > p.length)) return true;
  if (sufixos.some((s) => n.endsWith(s) && n.length > s.length)) return true;
  if (/pass$/.test(n) && !/passo$/.test(n)) return true;
  return false;
}

// Valor em forma de token: letra e digito juntos com cara de credencial
// gerada. Slug provado de campanha, id interno exato, arquivo com data,
// data, hora, dinheiro e percentual sao excecao estreita registrada e
// nao sao token. Qualquer outro token com grupo de digitos bloqueia,
// mesmo curto e mesmo em campo desconhecido.
function tokenFormaProvada(token) {
  if (/^(?:aprovacao|autocriacao|evento|alerta|decisao|lead)_[a-f0-9]{16}(?:_\d+)?$/.test(token)) return true;
  if (slugProvado(token)) return true;
  if (dataProvada(token)) return true;
  if (/^\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?$/.test(token)) return true;
  if (/^\d+(?:[.,]\d+)?%$/.test(token)) return true;
  if (/^v\d+(?:\.\d+){0,2}$/i.test(token)) return true;
  const arquivo = token.match(/^(.+)\.(csv|json|md|txt|pdf)$/i);
  if (arquivo && (slugProvado(arquivo[1]) || /^\d{4}-\d{2}-\d{2}$/.test(arquivo[1])
    || /^[a-z]+(?:-[a-z]+)*-\d{4}-\d{2}-\d{2}$/.test(arquivo[1]))) return true;
  if (/^[a-z]+(?:19|20)\d{2}$/.test(token)) return true;
  if (/^(?:19|20)\d{2}[a-z]+$/.test(token)) return true;
  return false;
}

function valorFormaToken(valor) {
  const token = String(valor || '').trim();
  if (!token || /\s/.test(token)) return false;
  if (tokenFormaProvada(token)) return false;
  if (/^\d{10,}$/.test(token)) return true;
  if (token.length < 7) return false;
  if (!/[a-z]/i.test(token) || !/\d/.test(token)) return false;
  if (/\d{3,}/.test(token)) return true;
  if (/[a-z]\d+[a-z]/i.test(token)) return true;
  if (/[a-z]/.test(token) && /[A-Z]/.test(token) && token.length >= 8) return true;
  if (/[_./+=~-]/.test(token) && (token.match(/\d/g) || []).length >= 3) return true;
  return false;
}

function tokenSoltoSuspeito(tokenBruto) {
  const token = String(tokenBruto || '').replace(/^[([{<"']+|[)\]}>"',;:!?]+$/g, '');
  if (!token) return false;
  if (tokenFormaProvada(token)) return false;
  if (emailLimpo(token)) return true;
  const atribuicao = token.match(/^([a-z][a-z0-9_]*)=([^&;]+)$/i);
  if (atribuicao && PARAMETROS_QUERY_PROVADOS.has(atribuicao[1].toLowerCase())
    && segmentoUrlProvado(atribuicao[2], 'query')) return false;
  if (tokenPareceUrl(token)) return !urlLimpaProvada(token);
  return valorFormaToken(token);
}

// Copia so para deteccao, volta 4: codificacao percentual repetida,
// escape unicode, entidade HTML, quoted-printable, quebra de linha
// dentro de palavra sensivel, barra invertida, largura zero, largura
// cheia, digito unicode de qualquer script, NFKC e acento nao mudam o
// segredo. Espaco e quebra colados em separador de URL tambem nao.
// O texto original nunca e alterado aqui.
function decodificarQuotedPrintable(texto) {
  let saida = String(texto || '').replace(/=\r\n|\r\n/g, (trecho) => (trecho.startsWith('=') ? '' : trecho));
  saida = saida.replace(/=\n/g, '');
  saida = saida.replace(/=\?[^?\s]+\?q\?([^?\s]+)\?=/gi, (_, corpo) => corpo.replace(/_/g, ' '));
  saida = saida.replace(/(?:=[0-9a-f]{2})+/gi, (trecho, deslocamento, inteiro) => {
    const bytes = [...trecho.matchAll(/=([0-9a-f]{2})/gi)].map((achado) => parseInt(achado[1], 16));
    const antes = inteiro[deslocamento - 1] || '';
    const depois = inteiro[deslocamento + trecho.length] || '';
    const dentroPalavra = /[a-z0-9]/i.test(antes) || /[a-z0-9]/i.test(depois);
    if (bytes.length === 1 && !dentroPalavra) return trecho;
    // Igual entre digitos e separador de sequencia agrupada, volta 5:
    // 123=456=78 nao vira quoted-printable e bloqueia como agrupado.
    if (bytes.length === 1 && /\d/.test(antes)) return trecho;
    const decodificado = Buffer.from(bytes).toString('utf8');
    if (!decodificado.includes('\uFFFD')) return decodificado;
    // Sequencia invalida nao e quoted-printable provado, volta 16:
    // assunto=fatura nao vira assunto tura. Byte ASCII imprimivel
    // continua decodificando para revelar palavra ofuscada.
    if (bytes.every((byte) => byte >= 32 && byte <= 126)) {
      return bytes.map((byte) => String.fromCharCode(byte)).join('');
    }
    return trecho;
  });
  return saida;
}
const RAIZES_SENSIVEIS_QUEBRA = [
  'senha', 'token', 'codigo', 'password', 'passcode', 'autenticador',
  'verificacao', 'confirmacao', 'temporario', 'pix', 'secret', 'segredo',
  'credential', 'credencial', 'bearer', 'authorization', 'cookie',
  'session', 'webhook', 'chave', 'acesso', 'fator', 'palavrapasse',
  'frasesecreta', 'verificador', 'validador', 'cupom', 'voucher',
  'seguranca', 'temporaria', 'secreta', 'secreto', 'passphrase',
  'secretword', 'accesskey', 'securitykey', 'numerosecreto', 'passe',
  'senhas', 'tokens', 'codigos', 'passwords', 'cupons', 'vouchers',
  'palavraspasse', 'frasessecretas', 'chavesseguranca', 'chavemestra',
  'chavedescartavel', 'chaveentrada', 'palavraentrada',
  'fraserecuperacao', 'passkey', 'auth', 'credencialtemporaria',
  'chaveliberacao', 'backupcodes', 'backupcode', 'recoverykey',
  'publickey', 'privatekey', 'segredos', 'secrets', 'pins', 'otps',
  'privatekeys', 'apikeys', 'secretkeys', 'accesskeys', 'masterkeys',
  'recoverykeys', 'sessionkeys', 'apisecrets', 'clientsecrets',
  'recoverycodes', 'palavrasecreta', 'palavrasssecretas',
  'segredocliente', 'segredoscliente', 'credenciais', 'credentials', 'autenticacao', 'autenticacoes', 'signingkeys', 'encryptionkeys', 'sshkeys', 'accesscodes', 'securitycodes', 'onetimecodes', 'dadoslogin', 'jwt', 'cookiesessao', 'certificadoprivado', 'magiclink', 'linkmagico', 'linkrecuperacao', 'linkredefinicao', 'linkconvite', 'linkativacao', 'seedphrase', 'recoveryphrase', 'mnemonicphrase', 'backupphrase', 'frasesemente', 'palavrasrecuperacao', 'logindetails', 'logininfo', 'informacoeslogin', 'detalheslogin', 'privatecertificate', 'signingcertificate', 'encryptioncertificate', 'serviceaccountkey', 'accountkey', 'deploykey', 'licensekey', 'activationkey', 'sharedkey', 'idsessao', 'identificadorsessao', 'cabecalhoautorizacao', 'authorizationheader', 'dadosbancarios', 'dadoscartao', 'walletseed',
];
function juntarQuebraPalavraSensivel(texto) {
  return String(texto || '').replace(
    /([a-z]{1,24})[ \t]*-?[ \t]*\r?\n[ \t]*([a-z]{1,24})/gi,
    (trecho, esquerda, direita) => {
      const junto = `${esquerda}${direita}`.toLowerCase();
      // Quebra dentro da palavra sensivel junta, volta 5: sen\nha vira
      // senha. Palavra inteira antes da quebra nao cola no valor:
      // codigo\nbanana continua codigo banana e bloqueia.
      for (const raiz of RAIZES_SENSIVEIS_QUEBRA) {
        if (junto === raiz) return junto;
        if (esquerda.toLowerCase() !== raiz
          && raiz.startsWith(esquerda.toLowerCase())
          && junto.startsWith(raiz)) {
          const resto = junto.slice(raiz.length);
          return resto ? `${raiz} ${resto}` : raiz;
        }
      }
      return trecho;
    },
  );
}
function varianteLeetspeak(texto) {
  const mapa = { 0: 'o', 1: 'i', 2: 'z', 3: 'e', 4: 'a', 5: 's', 6: 'g', 7: 't', 8: 'b', 9: 'g', '@': 'a', $: 's', '!': 'i', '|': 'i', '+': 't', '€': 'e', '£': 'l', '¥': 'y', '¢': 'c' };
  return String(texto || '').replace(/[a-z0-9@$!|+€£¥¢]{3,}/gi, (token) => {
    if (!/[a-z]/i.test(token) || !/[0-9@$!|+€£¥¢]/.test(token)) return token;
    const mapeado = [...token].map((c) => mapa[c] || c).join('');
    // Leetspeak so muda a copia quando vira palavra sensivel: campanha9,
    // BlackFriday2026 e data ISO nao viram outra palavra.
    return RAIZES_SENSIVEIS_QUEBRA.some((raiz) => mapeado.toLowerCase().includes(raiz))
      ? mapeado : token;
  });
}
function variantePalavraSensivelEspacada(texto) {
  return String(texto || '').replace(
    /(?:(?<![a-z0-9])[a-z0-9][^a-z0-9]+){2,}[a-z0-9](?![a-z0-9])/gi,
    (trecho) => {
      const junto = varianteLeetspeak(trecho.replace(/[^a-z0-9]/gi, '').toLowerCase());
      return RAIZES_SENSIVEIS_QUEBRA.some((raiz) => junto.includes(raiz)) ? junto : trecho;
    },
  );
}
// Separador entre letras de palavra sensivel, volta 6: til, mais,
// ponto medio, virgula, dois pontos, pipe e qualquer outro sinal
// entre letra e letra nao esconde senha, token ou codigo na copia.
// A sequencia so muda quando o junto vira raiz sensivel registrada.
// Rot13 e invertido de palavra sensivel, volta 5: fraun, gbxra,
// pbqvtb, cnffjbeq, ahnes, nekot e ogidoc sao senha, token, codigo e
// password na copia de deteccao. Token legitimo so muda quando a
// decodificacao vira raiz sensivel exata ou prefixo dela.
function varianteRot13Invertido(texto) {
  const rot13 = (token) => token.replace(/[a-z]/gi, (c) => {
    const base = c <= 'Z' ? 65 : 97;
    return String.fromCharCode(((c.charCodeAt(0) - base + 13) % 26) + base);
  });
  return String(texto || '').replace(/[a-z]{3,}/gi, (token) => {
    const candidatos = [rot13(token), [...token].reverse().join('')];
    for (const candidato of candidatos) {
      const baixo = candidato.toLowerCase();
      if (RAIZES_SENSIVEIS_QUEBRA.some((raiz) => baixo === raiz
        || baixo.startsWith(raiz))) return candidato;
    }
    return token;
  });
}
function normalizarParaDeteccao(valor) {
  let texto = String(valor || '');
  texto = decodificarQuotedPrintable(texto);
  texto = texto.replace(/\\u([0-9a-f]{4})/gi, (_, h) => String.fromCharCode(parseInt(h, 16)));
  texto = texto.replace(/&#(x[0-9a-f]+|\d+);/gi, (inteiro, corpo) => {
    const n = corpo[0].toLowerCase() === 'x' ? parseInt(corpo.slice(1), 16) : parseInt(corpo, 10);
    return n > 0 && n < 0x110000 ? String.fromCodePoint(n) : inteiro;
  });
  for (let i = 0; i < 4; i += 1) {
    const decodificado = texto.replace(/%([0-9a-f]{2})/gi, (_, h) => String.fromCharCode(parseInt(h, 16)));
    if (decodificado === texto) break;
    texto = decodificado;
  }
  texto = decodificarQuotedPrintable(texto);
  // Invisivel e combinante entre digitos e separador de sequencia
  // agrupada, volta 5: ZWJ, ZWNJ, soft hyphen e acento combinante
  // entre grupos nao somem para virar numero solto.
  texto = texto.replace(/(\d)[\u200b-\u200d\ufeff\u2060\u00ad\u034f\u061c\u180e]+(?=\d)/g, '$1 ');
  texto = texto.replace(/(\d)[\u0300-\u036f]+(?=\d)/g, '$1 ');
  texto = normalizarConfundiveis(texto);
  texto = texto.replace(/[\u200b-\u200d\ufeff\u2060\u00ad]/g, '');
  const larguraCheia = { '：': ':', '／': '/', '＼': '/', '＠': '@', '．': '.', '－': '-', '＿': '_', '＝': '=', '；': ';' };
  texto = texto.replace(/[：／＼＠．－＿＝；]/g, (c) => larguraCheia[c]);
  texto = texto.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  texto = juntarQuebraPalavraSensivel(texto);
  texto = texto.replace(/\\/g, '/');
  texto = texto.replace(/\s*([:\/@])\s*/g, '$1');
  return texto;
}

// URL com credencial em qualquer esquema, nao so lista conhecida.
// Usuario vazio depois das barras e senha, com ou sem arroba depois:
// kafka, cassandra e ldap sem arroba caem aqui, igual a redis com arroba.
// Usuario com senha tambem e segredo com ou sem arroba, exceto porta
// numerica de URL legitima, como https com porta 8080 e redis com 6379.
function contemUrlComCredencial(texto) {
  if (contemUrlNaoProvada(texto)) return true;
  const semIpv6 = texto.replace(/\b[a-z][a-z0-9+._-]*:\/\/\[[0-9a-f:]+\](?::\d{1,5})?/gi, 'url-ipv6');
  const esquema = '[a-z][a-z0-9+._-]*';
  if (new RegExp(`\\b${esquema}:/+:\\S+`, 'i').test(semIpv6)) return true;
  if (/\/+:\S+@/.test(semIpv6)) return true;
  if (new RegExp(`\\b${esquema}:/+[^\\s/:@]+:[^\\s/@]+@`, 'i').test(semIpv6)) return true;
  // Senha com espaco literal e arroba depois da segunda parte com digito.
  if (new RegExp(`\\b${esquema}:/+[^\\s/:@]+:[^\\s/@]{2,}\\s+(?=[a-z0-9]*\\d)[a-z0-9]{3,}@`, 'i').test(semIpv6)) return true;
  const semArroba = new RegExp(`\\b${esquema}:/+([^\\s/:@]+):([^\\s/@]{2,})`, 'gi');
  let achado;
  while ((achado = semArroba.exec(semIpv6)) !== null) {
    if (!/^\d{1,5}$/.test(achado[2])) return true;
  }
  // Esquema sem barras, qualquer esquema e nao so lista conhecida:
  // esquema com dois pontos duplos, esquema usuario senha com ou sem
  // arroba e esquema token com arroba sao credencial plausivel. Horario
  // e data nao entram porque a parte final e so digito. Rotulo provado
  // de contato com email nao entra, excecao registrada.
  if (new RegExp(`\\b${esquema}::[^\\s/@]{2,}`, 'i').test(semIpv6)) return true;
  const semBarras = new RegExp(`\\b(${esquema}):([^\\s/:@]{1,64}):([^\\s/@]{2,})`, 'gi');
  let achadoSemBarras;
  while ((achadoSemBarras = semBarras.exec(semIpv6)) !== null) {
    const rotulo = achadoSemBarras[1].toLowerCase();
    const senha = achadoSemBarras[3].replace(/[.,;:!?)\]}>"']+$/, '');
    if (['http', 'https', 'ftp', 'ws', 'wss'].includes(rotulo)) continue;
    if (/^\d+$/.test(senha)) continue;
    if (/[a-z]/i.test(senha) && /\d/.test(senha)) return true;
    if (senha.length >= 8 && /[a-z]/i.test(senha)) return true;
  }
  const esquemaToken = new RegExp(`\\b(${esquema}):([^\\s/:@]{6,})@`, 'gi');
  let achadoToken;
  while ((achadoToken = esquemaToken.exec(semIpv6)) !== null) {
    const rotulo = achadoToken[1].toLowerCase();
    if (rotulo === 'mailto') continue;
    if (rotulo === 'tel') return true;
    const token = achadoToken[2];
    if ((/[a-z]/i.test(token) && /\d/.test(token)) || token.length >= 12) return true;
  }
  // Query e fragmento de URL: parametro fora da excecao provada de
  // campanha com valor bloqueia, incluindo codigo em fragmento, e
  // fragmento solto em forma de token bloqueia. Fragmento de secao
  // comum, como precos, continua aceito.
  const parametrosProvados = PARAMETROS_QUERY_PROVADOS;
  const trechos = semIpv6.match(/[?#][^\s<>"']+/g) || [];
  for (const trecho of trechos) {
    const corpo = trecho.slice(1);
    if (!corpo.includes('=')) {
      const limpo = corpo.replace(/[.,;:!?)\]}>"']+$/, '');
      if (trecho[0] === '#' && !limpo.replace(/^\//, '').split('/').every((parte) => segmentoUrlProvado(parte, 'fragmento'))) return true;
      if (trecho[0] === '?' && !segmentoUrlProvado(limpo, 'query')) return true;
      continue;
    }
    for (const par of corpo.split(/[&;]/)) {
      const igual = par.indexOf('=');
      if (igual < 1) continue;
      const nome = par.slice(0, igual).toLowerCase();
      const valor = par.slice(igual + 1).replace(/[.,;:!?)\]}>"']+$/, '');
      if (!parametrosProvados.has(nome)) return true;
      if (['plano', 'plan', 'tema', 'theme', 'topico', 'topic', 'assunto', 'subject', 'periodo', 'period', 'categoria', 'category', 'busca', 'search'].includes(nome)
        && tokensCaminho(valor).some((token) => tokenSensivelForteUrl(token))) return true;
      if (!segmentoUrlProvado(valor, 'query')) return true;
    }
  }
  return false;
}

// Pix em qualquer ordem e formato, 18/12/2026: valor antes ou depois do
// marcador, agrupado com espaco, ponto ou hifen, sem a palavra pix em
// forma de cpf, cnpj, telefone, uuid e codigo copia e cola, e marcador
// homoglifo ou ofuscado bloqueiam. Mencao sem valor, dinheiro em reais,
// data e hora sao excecao estreita e continuam aceitos.
function limparFormasProvadas(texto) {
  let t = String(texto || '');
  // URL limpa provada e arquivo com data saem antes da sequencia de
  // digitos: rota provada nao e documento disfarcado.
  t = t.split(/(\s+)/).map((parte) => {
    const limpo = parte.replace(/^[([{<"']+|[)\]}>"',;:!?]+$/g, '');
    return tokenPareceUrl(limpo) && urlLimpaProvada(limpo) ? ' url ' : parte;
  }).join('');
  return t
    .replace(/\bcodigo\s+(?:de\s+)?(?:barras|rastreio)\s+[a-z0-9][a-z0-9\s.-]*\b/gi, ' codigo dominio ')
    .replace(/\bcodigo\s+postal\s+\d{5}-?\d{3}\b/gi, ' codigo dominio ')
    .replace(/\bcodigo\s+(?:da\s+)?campanha\s+(?:19|20)\d{2}\b/gi, ' codigo dominio ')
    .replace(/\bcodigo\s+(?:do\s+)?produto\s+\d{1,6}\b/gi, ' codigo dominio ')
    .replace(/r\$\s*\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?/gi, ' dinheiro ')
    .replace(/\b[a-z]+(?:-[a-z]+)*-\d{4}-\d{2}-\d{2}\.(?:csv|json|md|txt|pdf)\b/gi, ' arquivo ')
    .replace(/\b\d{4}[-/.]\d{2}[-/.]\d{2}(?:[t ]\d{1,2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:z|[+-]\d{2}:?\d{2})?)?\b/gi, ' data ')
    .replace(/\b\d{2}[-/.]\d{2}[-/.]\d{4}(?:[t ]\d{1,2}:\d{2}(?::\d{2})?)?\b/g, ' data ')
    .replace(/\b(?:19|20)\d{2}\s*[-/]\s*(?:19|20)\d{2}\b/g, ' anos ')
    .replace(/\b\d{1,2}:\d{2}(?::\d{2})?\b/g, ' hora ')
    .replace(/\b\d+(?:[.,]\d+)?%/g, ' percentual ')
    .replace(/\bv\d+(?:\.\d+){1,3}\b/gi, ' versao ')
    .replace(/(?<!\d[^\p{L}\p{N}])\b\d{1,3}(?:\.\d{3})+(?:,\d{1,2})?\b(?![^\p{L}\p{N}]\d)/gu, ' numero ')
    .replace(/(?<!\d[^\p{L}\p{N}])\b\d+[.,]\d{1,2}\b(?![^\p{L}\p{N}]\d)/gu, ' numero ');
}

// Sequencia de digitos, volta 4: qualquer separador nao alfanumerico ou
// emoji entre grupos, total de 8 ou mais, bloqueia em texto livre.
// Data, hora, dinheiro, percentual, milhar, decimal, versao, faixa de
// anos, arquivo com data e URL limpa provada sao forma provada e saem
// antes. Campo numerico provado e excecao registrada fora daqui.
function contemSequenciaDigitos(texto) {
  const t = limparFormasProvadas(texto);
  const sequencias = t.match(/\d+(?:[^\p{L}\p{N}]+?\d+)+/gu) || [];
  for (const sequencia of sequencias) {
    const total = (sequencia.match(/\d/g) || []).length;
    if (total >= 8) return true;
  }
  return false;
}

function contemDocumentoOuTelefone(texto, opcoes = {}) {
  const t = limparFormasProvadas(texto);
  if (!opcoes.campoNumericoProvado && contemSequenciaDigitos(texto)) return true;
  // Campo numerico provado nao libera documento ou telefone na forma
  // agrupada conhecida, volta 4.
  if (/\b\d{3}[.\s-]\d{3}[.\s-]\d{3}[-\s]\d{2}\b/.test(t)) return true;
  if (/\b\d{2}[.\s]\d{3}[.\s]\d{3}[/\s]\d{4}[-\s]\d{2}\b/.test(t)) return true;
  if (/\b(?:55[\s-]?)?\(?\d{2}\)?[\s-]?9\d{4}[-\s]\d{4}\b/.test(t)) return true;
  if (/\b\d{11}\b/.test(t) || /\b\d{14}\b/.test(t)) return true;
  if (/\b55\d{10,11}\b/.test(t)) return true;
  // Celular sem DDD, 9 mais oito digitos, fora de campo proprio.
  if (/\b9\d{8}\b/.test(t)) return true;
  return false;
}

// Codigo ditado letra a letra ou em pares, como a b c 9 8 7 6 5 4,
// ab,cd,98,76,54 e 98|76|54|32|10, com qualquer separador entre
// tokens curtos. Lista so de letras e frase comum nao entram.
function contemSequenciaEspacadaCodigo(texto, minimo = 8) {
  const t = String(texto || '').toLowerCase();
  const separador = '[^a-z0-9]+';
  const sequencias = t.match(new RegExp(`(?<![a-z0-9])(?:[a-z0-9]${separador}){5,}[a-z0-9](?![a-z0-9])`, 'g')) || [];
  for (const sequencia of sequencias) {
    const tokens = sequencia.split(/[^a-z0-9]+/).filter(Boolean);
    const digitos = tokens.filter((token) => /\d/.test(token)).length;
    const letras = tokens.filter((token) => /[a-z]/.test(token)).length;
    if (tokens.length >= minimo && digitos >= 3 && (letras >= 1 || digitos >= 8)) return true;
  }
  const pares = t.match(new RegExp(`(?<![a-z0-9])(?:[a-z0-9]{1,2}${separador}){3,}[a-z0-9]{1,2}(?![a-z0-9])`, 'g')) || [];
  for (const sequencia of pares) {
    const tokens = sequencia.split(/[^a-z0-9]+/).filter(Boolean);
    // Conector comum separa frase de codigo, nao esconde o codigo:
    // cada segmento entre conectores e julgado sozinho.
    const segmentos = [[]];
    for (const token of tokens) {
      if (['em', 'de', 'da', 'do', 'as', 'os', 'ao', 'na', 'no', 'se', 'eu', 'foi', 'era'].includes(token)) segmentos.push([]);
      else segmentos[segmentos.length - 1].push(token);
    }
    for (const segmento of segmentos) {
      const junto = segmento.join('');
      const digitos = (junto.match(/\d/g) || []).length;
      const letras = (junto.match(/[a-z]/g) || []).length;
      if (segmento.length >= 4 && junto.length >= 8 && digitos >= 3 && letras >= 1) return true;
    }
  }
  return false;
}

// Email em texto livre bloqueia sempre, volta 3: beneficiario, credor,
// reembolsar, manda pra, envia para, quitar, meu email para receber,
// identificador de recebimento e ted mostraram que contexto nao separa
// contato de chave. So campo email provado sem contexto irmao passa.
function contemEmailComContextoPagamento(texto) {
  const t = String(texto || '').toLowerCase();
  for (const achado of t.matchAll(/[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}/g)) {
    let inicio = achado.index;
    while (inicio > 0 && !/\s/.test(t[inicio - 1])) inicio -= 1;
    const fimRelativo = t.slice(achado.index).search(/\s/);
    const fim = fimRelativo === -1 ? t.length : achado.index + fimRelativo;
    const token = t.slice(inicio, fim).replace(/^[([{<"']+|[)\]}>"',;:!?]+$/g, '');
    // Usuario simples em URL limpa provada nao e email em texto livre.
    if (/^https?:\/\//.test(token) && urlLimpaProvada(token)) continue;
    return true;
  }
  if (/\b[a-z0-9._%+-]+\s*(?:\[at\]|\(at\)|\bat\b|\barroba\b)\s*[a-z0-9-]+\s*(?:\[dot\]|\(dot\)|\bdot\b|\bponto\b|\.)\s*(?:com|com\.br|net|org|io|app|dev|br)\b/.test(t)) return true;
  return false;
}

function contemValorPix(texto, opcoes = {}) {
  const t = limparFormasProvadas(texto.toLowerCase());
  if (/[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}/.test(t)) return true;
  if (/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/.test(t)) return true;
  if (/[0-9a-f]{8} [0-9a-f]{4} [0-9a-f]{4} [0-9a-f]{4} [0-9a-f]{12}/.test(t)) return true;
  if (contemDocumentoOuTelefone(t, opcoes)) return true;
  if (contemSequenciaEspacadaCodigo(t, 6)) return true;
  if (/\b\d{4,5}[-. ]\d{4}\b/.test(t)) return true;
  if (/\b\d{3}\.\d{3}\.\d{3}\/\d{2}\b/.test(t)) return true;
  if (/\b000201[0-9a-z]{20,}/.test(t.replace(/[\s.-]/g, ''))) return true;
  // Agrupado alfanumerico perto do marcador: abc 987 654.
  const agrupados = t.match(/\b[a-z0-9]{2,6}(?: [a-z0-9]{2,6}){1,3}\b/g) || [];
  for (const agrupado of agrupados) {
    const grupos = agrupado.split(' ');
    const junto = grupos.join('');
    const digitos = (junto.match(/\d/g) || []).length;
    if (junto.length >= 9 && /[a-z]/.test(junto) && digitos >= 3
      && grupos.some((g) => /[a-z]/.test(g) && g.length <= 4)
      && !/^(?:19|20)\d{2}$/.test(grupos.at(-1))) return true;
  }
  const tokens = t.split(/[^a-z0-9]+/).filter(Boolean);
  for (const token of tokens) {
    if (/^\d{4,}$/.test(token) && !/^(?:19|20)\d{2}$/.test(token)) return true;
    if (token.length >= 4 && /[a-z]/.test(token) && /\d/.test(token)
      && !/^numero\d{1,2}$/.test(token)
      && !/^[a-z]+(?:19|20)\d{2}$/.test(token)) return true;
  }
  return false;
}

function contemPixComValor(texto, opcoes = {}) {
  const t = texto.toLowerCase();
  if (/\b(?!pixel|pixabay)pix(?=[a-z]*\d)[a-z0-9]{5,}\b/.test(t)) return true;
  // Sem a palavra pix: documento, telefone, uuid e copia e cola ja sao
  // valor de pix em qualquer destino de texto livre.
  if (contemDocumentoOuTelefone(t, opcoes)) return true;
  if (/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/.test(t)) return true;
  if (/\b000201[0-9a-z]{20,}/.test(limparFormasProvadas(t).replace(/[\s.-]/g, ''))) return true;
  if (/br\.gov\.bcb\.pix/.test(t)) return true;
  const marcador = '(?:chave[\\s._-]*(?:de[\\s._-]*)?(?:p+[\\s._/|-]*[i1!|][\\s._/|-]*x+|pagamento|transferencia)|p+[\\s._/|-]*[i1!|][\\s._/|-]*x+(?:[\\s._-]*key)?|chavepix|pixkey|copia[\\s._-]*e[\\s._-]*cola|dados[\\s._-]*(?:para[\\s._-]*)?(?:pagamento|transferencia|deposito)|transferencia[\\s._-]*para|deposito[\\s._-]*para|pagamento[\\s._-]*para|(?:minha[\\s._-]+)?chave(?:[\\s._-]+(?:e|eh))?|pagar|transferir|depositar|recebedor|favorecido|beneficiario|beneficiaria|credor|credora|reembolsar|reembolso|quitar|quitacao|manda[\\s._-]+(?:pra|para)|envia[\\s._-]+(?:pra|para)|mandar[\\s._-]+(?:pra|para)|enviar[\\s._-]+(?:pra|para)|identificador[\\s._-]*(?:de[\\s._-]*)?recebimento|email[\\s._-]+para[\\s._-]+receber|ted|doc[\\s._-]+bancario)';
  const regex = new RegExp(`(?<![a-z0-9])${marcador}(?!(?:el|abay)[a-z]*\\b)`, 'gi');
  let achado;
  while ((achado = regex.exec(t)) !== null) {
    const depois = t.slice(achado.index + achado[0].length, achado.index + achado[0].length + 140);
    const antes = t.slice(Math.max(0, achado.index - 90), achado.index);
    // Atribuicao com dois pontos ou igual e sensivel mesmo sem valor depois.
    if (/^["']?\s*[:=]/.test(depois)) return true;
    if (contemValorPix(depois, opcoes)) return true;
    if (contemValorPix(antes, opcoes)) return true;
  }
  // Chave, agencia e conta com numero perto, sem palavra pix.
  if (/\b(?:agencia|conta(?:[\s._-]*corrente)?|banco)\b[^\n]{0,40}\d{4,}/.test(t)
    && /\b(?:agencia|conta[\s._-]*corrente)\b/.test(t)) return true;
  return false;
}

// Combinacao estrutural com valor, volta 10: nao e frase da lista.
// Cabeca e qualificador em qualquer ordem, com conector opcional
// entre eles, mais valor depois bloqueia. Link, url e endereco com
// acesso, recuperacao, redefinicao, convite, ativacao, temporario,
// unico, secreto, privado, magico, reset, sign-in, login, access,
// recovery, invitation, activation, one-time e temporary sao a
// mesma familia. Dados, informacoes, detalhes, details, info e
// numero com conta, banco, cartao, pagamento, login e sessao sao a
// mesma familia. Recovery e backup words, palavras backup, digital
// certificate, frase carteira, header autorizacao e identificador
// login entram pela mesma regra de par. Estado comum, dominio
// publico provado e adverbio depois do par nao sao valor, valor
// fora disso depois do par bloqueia mesmo apos estado.
function contemCombinacaoEstrutural(texto) {
  // CamelCase e colado, volta 11: linkTemporario, linktemporario,
  // urlprivada, dadospagamento, paymentdetails e recoverywords
  // tokenizam no par estrutural sem apagar inicial.
  // URL limpa provada sai da combinacao, volta 15: rota publica
  // assinatura precos dentro de URL ja foi julgada por
  // urlLimpaProvada e caminhoSensivelComToken, nao e valor antes
  // nem depois de cabeca. URL nao provada ja bloqueou antes.
  const semUrlLimpa = String(texto || '').split(/(\s+)/).map((parte) => {
    const limpo = parte.replace(/^[([{<\"']+|[)\]}>\"',;:!?]+$/g, '');
    return tokenPareceUrl(limpo) && urlLimpaProvada(limpo) ? ' url ' : parte;
  }).join('');
  const brutos = semUrlLimpa
    .replace(/([a-z0-9])([A-Z])/g, '$1 $2')
    .replace(/([A-Z]+)([A-Z][a-z])/g, '$1 $2')
    .toLowerCase().split(/[^a-z0-9]+/).filter(Boolean)
    .flatMap(segmentarColadoEstrutural);
  const tokens = [];
  for (let i = 0; i < brutos.length; i += 1) {
    const par = `${brutos[i]} ${brutos[i + 1] || ''}`;
    if (par === 'sign in') { tokens.push('signin'); i += 1; }
    else if (par === 'sign up') { tokens.push('signup'); i += 1; }
    else if (par === 'one time') { tokens.push('onetime'); i += 1; }
    else if (par === 'set up') { tokens.push('setup'); i += 1; }
    // Duracao curta e validade curta ou limitada, volta 13:
    // link de curta duracao, link validade curta, short lived
    // link, time limited link e limited time link sao o mesmo
    // qualificador descartavel do link perecivel.
    else if (par === 'curta duracao' || par === 'duracao curta') { tokens.push('curtaduracao'); i += 1; }
    else if (par === 'validade curta' || par === 'curta validade') { tokens.push('validadecurta'); i += 1; }
    else if (par === 'validade limitada' || par === 'limitada validade') { tokens.push('validadelimitada'); i += 1; }
    else if (par === 'short lived') { tokens.push('shortlived'); i += 1; }
    else if (par === 'time limited') { tokens.push('timelimited'); i += 1; }
    else if (par === 'limited time') { tokens.push('limitedtime'); i += 1; }
    else tokens.push(brutos[i]);
  }
  // Conector entre cabeca e qualificador ou depois do par, volta 11:
  // destinado a, destinado ao, referentes a, referente ao e sobre
  // nao escondem o par nem o valor. Uso entre cabeca e qualificador
  // e uso unico e uso temporario na mesma regra.
  const conectores = new Set(['de', 'do', 'da', 'dos', 'das', 'para', 'pra', 'of', 'the', 'for', 'em', 'no', 'na', 'nos', 'nas', 'ao', 'aos', 'a', 'o', 'um', 'uma', 'com', 'by', 'e', 'eh', 'pelo', 'pela', 'por', 'via', 'uso', 'use', 'destinado', 'destinada', 'destinados', 'destinadas', 'referente', 'referentes', 'relativo', 'relativa', 'relativos', 'relativas', 'relacionado', 'relacionada', 'relacionados', 'relacionadas', 'sobre', 'acerca', 'quanto', 'intended', 'regarding', 'related', 'pertaining', 'directed', 'voltado', 'voltada', 'voltados', 'voltadas', 'direcionado', 'direcionada', 'direcionados', 'direcionadas', 'pertinente', 'pertinentes', 'destino', 'fins', 'fim', 'to', 'as', 'os', 'concernente', 'concernentes', 'alusivo', 'alusiva', 'alusivos', 'alusivas', 'tocante', 'tocantes', 'visando', 'finalidade', 'efeito', 'relacao', 'proposito', 'objetivo', 'intuito', 'purpose', 'purposes', 'concerning', 'relation', 'regard', 'aimed', 'aiming', 'objective', 'intent', 'intention', 'view', 'at', 'with', 'in', 'on']);
  // Classe estrutural de conector, volta 13: gerundio, participio,
  // adjetivo em nte ou ivo e substantivo de finalidade entre
  // cabeca e qualificador nao escondem o par, como dados
  // concernentes a pagamento, dados alusivos a pagamento, dados
  // tocantes a pagamento, dados visando pagamento, dados com
  // finalidade de pagamento, dados para efeito de pagamento,
  // dados em relacao a pagamento e link for the purpose of
  // access. Estado depois do par continua passando sem valor.
  const conectorEstrutural = (token) => conectores.has(token)
    || ['expirado', 'expirada', 'registrado', 'registrada', 'configurado', 'configurada', 'revogado', 'revogada', 'vencido', 'vencida', 'invalido', 'invalida', 'usado', 'usada', 'antigo', 'antiga', 'velho', 'velha', 'inativo', 'inativa', 'removido', 'removida', 'antigo', 'antiga'].includes(token)
    || (!VOCABULARIO_ESTRUTURAL_COLADO.has(token)
      && /^(?:visando|objetivando|buscando|intencionando|pretendendo|mirando|apontando|destinad|voltad|direcionad|relacionad|referid|ligad|associad|vinculad|orientad|focad|apontad|encaminhad|conectad|concernent|pertinent|referent|tocant|respeitant|atinent|correspondent|alusiv|relativ|respectiv)/.test(token));
  const radical = (token) => {
    let valor = token;
    if (valor.length > 3 && valor.endsWith('s')) valor = valor.slice(0, -1);
    if (valor.length > 3 && /[aoe]$/.test(valor)) valor = valor.slice(0, -1);
    return valor;
  };
  const semValor = new Set((
    'ok sim nao nenhum nenhuma fora dentro expirado expirada vencido vencida configurado configurada invalido invalida revogado revogada ausente presente ativo ativa enviado enviada recebido recebida solicitado solicitada gerado gerada criado criada trocado trocada definido definida cadastrado cadastrada aprovado aprovada assinado assinada atualizado atualizada renovado renovada confirmado confirmada validado validada verificado verificada aceito aceita processado processada concluido concluida disponivel funcionando operacional normal pronto pronta valido valida forte fraca segura longo longa curto curta correta incorreta errado errada certo certa novo nova antigo antiga atual pendente aguardando liberado liberada resolvido resolvida corrigido corrigida sanado sanada superado superada negado negada descartado descartada desbloqueado desbloqueada autorizado autorizada pago paga operante rodando acessivel carregado carregada quitado quitada liquidado liquidada registrado registrada expired configured revoked invalid active registered approved updated confirmed verified delivered sent received processed completed enabled created generated available working operational ready portal ajuda suporte equipe cliente conta usuario google facebook meta apple microsoft github email campanha produto loja pagina site servico sistema plano contrato pedido filial unidade setor area zona regiao cidade bairro pagamento risco humano postal barras rastreio sku item categoria marca modelo aparelho anuncio conjunto banco cartao help support team customer account user campaign product store page service system plan contract order payment risk human home inicio precos contato sobre blog noticias news guide guia stories historias cases depoimentos publico publica livre gratuito gratuita gratis aberto aberta fonte design cor cores tipografia espacamento boleto credito debito fatura mensal anual semestral trimestral semanal diario diaria basico premium free pro empresarial familiar individual corporativo profissional foi foram esta estao era eram ja ainda tambem ontem hoje agora amanha depois antes anteriormente yesterday today now updated relatorio relatorios resumo checklist interno interna leitura anterior revisao empresa anunciante uso use destinado destinada destinados destinadas referente referentes relativo relativa relacionado relacionada sobre acerca pertinente pertinentes voltado voltada voltados voltadas direcionado direcionada direcionados direcionadas destino fins fim removido removida removidos removidas excluido excluida excluidos excluidas apagado apagada deletado deletada recomendada recomendado recomendadas recomendados obrigatoria obrigatorio obrigatorias obrigatorios necessaria necessario necessarias necessarios usado usada usados usadas inativo inativa inativos inativas desativado desativada bloqueado bloqueada suspenso suspensa cancelado cancelada encerrado encerrada utilizado utilizada consumido consumida concernente concernentes alusivo alusiva alusivos alusivas tocante tocantes visando finalidade efeito relacao proposito objetivo intuito purpose purposes concerning relation regard aimed aiming objective intent intention'
  ).split(' ').map(radical));
  // Cabeca ou qualificador vizinho nao e valor, volta 11: link uso
  // unico e uso unico link sem valor passam, com valor bloqueiam.
  for (const palavra of VOCABULARIO_ESTRUTURAL_COLADO) semValor.add(radical(palavra));
  const grupos = GRUPOS_ESTRUTURAIS_SEGREDO.map(([ladoA, ladoB]) => [new Set(ladoA), new Set(ladoB)]);
  // Posicao do valor, volta 14: conector nao e a porta e sinonimo
  // de descartavel nao e a porta. Cabeca sensivel com token de
  // valor depois dela, depois do qualificador ou depois do estado
  // bloqueia independente do conector antes da cabeca, como dados
  // tratando de pagamento banana, endereco remetendo a login
  // banana, frase aludindo a carteira banana, data relating to
  // payment banana, link breve banana, link publico banana e
  // acesso breve expirado banana. Estado, qualificador, destino
  // comum e conector sem valor depois passam, como link
  // referindo a acesso expirado, acesso breve expirado, link
  // acesso suporte e dados aludindo a pagamento expirado.
  // Qualificador e conector sao classe morfologica: gerundio,
  // participio, adjetivo em vel, ivo, ico, al, ante, ente, ado,
  // ida, aneo e orio, e substantivo de finalidade, nao lista de
  // conector novo. Valor e token desconhecido fora dessa classe,
  // como banana e abc123, na posicao depois da cabeca.
  const benignoExtra = new Set((
    'vez vezes expresso expressa imediato imediata fugidio fugidia breve breves portatil simples industrial profissional domestica domestico pesada leve fina grossa longa curto curta curtos curtas prazo prazos vida duracao validade expiracao tempo tempos term short brief burner one off limited expiring ref referencia referencias identificador identificadores importa importam como zero esperado esperada invalido invalida negativo negativa metrica metricas campo campos reconhecido reconhecida mapeamento silencio duplicada duplicado divergente colunas valores diferentes centavos fracionario plataforma coluna ausente linha unitario unitaria cliques clique clicks click impressoes impressions leads conversas conversations vendas sales compras purchases pedidos orders usuarios users sessoes sessions visualizacoes views comentarios comments compartilhamentos shares salvamentos saves curtidas likes seguidores followers inscritos assinantes subscribers downloads instalacoes installs cadastros registrations agendamentos schedules reservas bookings matriculas participantes participants visitantes visitors acessos reproducoes plays engajamentos engagements interacoes interactions reacoes reactions link links url urls endereco enderecos acesso acessos access key keys chave chaves service servico busca local captacao whatsapp google meta instagram facebook youtube black friday oferta ofertas promocao desconto rotina rotinas janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro january february march april may june july august september october november december envio envios recebimento recebimentos processo procedimento etapa fluxo operacao leitura revisao analise conferencia validacao confirmacao verificacao copia cola sem nao nenhum nenhuma mes meses ano anos dia dias semana semanas valor valores codigo codigos chave chaves receber pagar transferir depositar enviar desconto promocional promocao cupom voucher azul vermelho vermelha verde preto preta branco branca amarelo amarela rosa cinza marrom laranja roxo roxa dourado dourada prateado prateada bege turquesa violeta pequeno pequena grande medio media claro clara escuro escura fixa fixo ajustavel regulavel articulada serifada primaria primario secundaria layout container titulo texto borda linha fonte margem raio altura largura contraste elevacao opacidade sombra cor cores tipografia espacamento padding radius shadow typography color spacing breakpoint icone cabecalho rodape menu formulario tabela grafico alerta sucesso botao tema tamanho alinhamento monthly annual numero postal produto campanha rastreio barras area risco humano comercial comerciais social sociais digital digitais assinada assinado mensal mensais anual anuais semanal semanais diario diaria diarias suporte portal sistema relatorio campanha natal loja site servico produto cliente conta usuario equipe ajuda duvidas faq guia blog noticias artigo termos privacidade politica precos planos plano assinatura cadastro pedido entrega reembolso garantia troca devolucao contato sobre inicio home pagina catalogo ofertas parceiros empresa institucional mentoria consultoria instalacao tecnologia programacao design marketing vendas negocio negocios saude educacao esporte cultura ciencia arte musica moda beleza viagem turismo logistica contabilidade engenharia arquitetura psicologia nutricao fitness idiomas historia literatura cinema fotografia software internet pintura eletrica costura ingles espanhol frances alemao reembolso manutencao limpeza transporte reforma construcao intencao proposito objetivo finalidade motivo razao meta vistas respeito conexao relacao purpose purposes connection respect meant designed relating referring expira expiram vence vencem dura duram que sera serao esta estao feito feita realizado realizada efetuado efetuada corrente poupanca salario universitaria conjunta credito debito boleto fatura faturas documento documentos arquivo arquivos pix cartao cartoes mensalidade mensalidades recorrente recorrentes vitalicio vitalicia lifetime quarterly weekly daily yearly semestral trimestral quinzenal bimestral gratuito gratuita gratis livre publico publica publicos publicas privado privada secretos secreta secreto unico unica magico magica temporario temporaria descartavel efemero efemera provisorio provisoria passageiro passageira perecivel volatil transitorio transitoria momentaneo momentanea fugaz expiravel instantaneo instantanea relampago autodestrutivo autodestrutiva reduzido reduzida limitado limitada expirante expirantes'
  ).split(' '));
  const ehBenigno = (token) => semValor.has(radical(token)) || benignoExtra.has(token) || complementoBenignoToken(token)
    || conectores.has(token)
    || ['de', 'do', 'da', 'dos', 'das', 'para', 'pra', 'com', 'em', 'no', 'na', 'nos', 'nas', 'ao', 'aos', 'a', 'o', 'um', 'uma', 'e', 'eh', 'ou', 'or', 'por', 'pelo', 'pela', 'via', 'of', 'the', 'for', 'to', 'in', 'on', 'with', 'que', 'se', 'foi', 'esta', 'ja', 'ainda', 'ontem', 'hoje', 'agora', 'amanha', 'depois', 'antes'].includes(token)
    || /^(?:19|20)\d{2}$/.test(token)
    || (token.length >= 5 && /(?:ndo|ing|vel|veis|ivo|iva|ivos|ivas|ico|ica|icos|icas|al|ais|oso|osa|osos|osas|ante|antes|ente|entes|ado|ada|ados|adas|ido|ida|idos|idas|aneo|anea|aneos|aneas|orio|oria|orios|orias|avel|ivel|ovel|eiro|eira|eiros|eiras|issimo|issima|issimos|issimas|inho|inha|inhos|inhas|zinho|zinha|ed|ar|er|ir)$/.test(token));
  const ehValor = (token) => Boolean(token) && token.length >= 2 && !ehBenigno(token)
    && !/^\d+$/.test(token) && !/^numero\d{1,2}$/.test(token);
  // Complemento so na cabeca certa, volta 16: ehBenigno sem cabeca
  // continua para enchimento generico, mas depois ou antes de
  // cabeca sensivel o complemento precisa ser da categoria da
  // cabeca. Biblioteca depois de senha, token, saldo, cobranca e
  // checkout e valor, depois de link, url, endereco e acesso e
  // destino publico.
  const ehBenignoPara = (token, cabeca) => {
    // Cauda de dominio comum, volta 17: senha expirada e trocada
    // pelo cliente e mencao de estado com dono comum, cliente nao
    // e valor. Valor depois de cliente continua bloqueando.
    if (['cliente', 'clientes', 'customer', 'customers', 'numero', 'number', 'is', 'are', 'was', 'were', 'be', 'been', 'everything', 'all'].includes(token)) return true;
    // Qualificador de documento so na cabeca certa, volta 19:
    // funcionamento so em alvara, veiculo so em placa, funcionario
    // so em matricula, medico so em laudo, receita, diagnostico e
    // atestado, mei so em das, vida e saude so em seguro, serie so
    // em numero e id so em voter e employee. Estado depois do
    // qualificador passa sem valor e valor depois bloqueia.
    const qualificadorDocumento = {
      funcionamento: ['alvara', 'alvaras'],
      veiculo: ['placa', 'placas', 'chassi', 'renavam'],
      veiculos: ['placa', 'placas'],
      funcionario: ['matricula', 'matriculas'],
      funcionaria: ['matricula', 'matriculas'],
      funcionarios: ['matricula', 'matriculas'],
      medico: ['laudo', 'laudos', 'receita', 'diagnostico', 'atestado', 'atestados', 'prontuario', 'honorarios'],
      medica: ['laudo', 'receita', 'diagnostico', 'atestado'],
      medicos: ['laudo', 'honorarios'],
      clinico: ['diagnostico', 'laudo'],
      clinica: ['diagnostico', 'laudo'],
      mei: ['das'],
      vida: ['seguro', 'seguros'],
      saude: ['seguro', 'seguros', 'plano', 'planos'],
      auto: ['seguro', 'seguros'],
      residencial: ['seguro', 'seguros'],
      serie: ['numero', 'numeros'],
      id: ['voter', 'employee'],
      estadual: ['inscricao', 'inscricoes'],
      municipal: ['inscricao', 'inscricoes'],
      seguro: ['apolice', 'apolices'],
      seguros: ['apolice', 'apolices'],
      insurance: ['life', 'health'],
      prescription: ['medical'],
      diagnosis: ['medical'],
      report: ['medical'],
      plate: ['vehicle', 'license'],
      registration: ['voter'],
      profissional: ['registro'],
      motorista: ['carteira', 'carteiras'],
      nascimento: ['certidao', 'certidoes', 'data'],
      score: ['credito', 'creditos', 'credit'],
    };
    if ((qualificadorDocumento[token] || []).includes(cabeca)) return true;
    if (['score', 'scores', 'pontuacao'].includes(token)) return true;
    if (COMPLEMENTO_CATEGORIA_POR_TOKEN.has(token)) {
      return complementoBenignoParaCabeca(token, cabeca);
    }
    return semValor.has(radical(token)) || benignoExtra.has(token)
      || conectores.has(token)
      || ['de', 'do', 'da', 'dos', 'das', 'para', 'pra', 'com', 'em', 'no', 'na', 'nos', 'nas', 'ao', 'aos', 'a', 'o', 'um', 'uma', 'e', 'eh', 'ou', 'or', 'por', 'pelo', 'pela', 'via', 'of', 'the', 'for', 'to', 'in', 'on', 'with', 'que', 'se'].includes(token)
      || /^(?:19|20)\d{2}$/.test(token)
      || (token.length >= 5 && /(?:ndo|ing|vel|veis|ivo|iva|ivos|ivas|ico|ica|icos|icas|al|ais|oso|osa|osos|osas|ante|antes|ente|entes|ado|ada|ados|adas|ido|ida|idos|idas|aneo|anea|aneos|aneas|orio|oria|orios|orias|avel|ivel|ovel|eiro|eira|eiras|issimo|issima|issimos|issimas|inho|inha|inhos|inhas|zinho|zinha|ed|ar|er|ir)$/.test(token));
  };
  const ehValorPara = (token, cabeca) => Boolean(token) && token.length >= 2 && !ehBenignoPara(token, cabeca)
    && !/^\d+$/.test(token) && !/^numero\d{1,2}$/.test(token);
  // Dominio comum antes da cabeca nao e valor, volta 16: relatorio
  // link acesso e data regarding signin passam, relatorio depois
  // de senha continua valor disfarcado de complemento.
  // Complemento, verbo e qualificador antes da cabeca, volta 17:
  // politica de senha, cliente usa senha, refresh token e session
  // cookie sao mencao ou qualificador antes, nao valor antes.
  // Valor antes continua banana e abc123 fora do complemento.
  const ehValorAntesPara = (token, cabeca) => ehValorPara(token, cabeca)
    && !semValor.has(radical(token)) && !benignoExtra.has(token)
    && !COMPLEMENTO_CATEGORIA_POR_TOKEN.has(token)
    && !['data', 'date', 'relatorio', 'report', 'refresh', 'access', 'id', 'session', 'sessao', 'private', 'public', 'api', 'secret', 'master', 'recovery', 'security', 'signing', 'encryption', 'ssh', 'auth', 'bearer', 'cookie', 'cookies', 'driver', 'drivers', 'driving', 'medical', 'health', 'patient', 'social', 'nosso', 'nossa'].includes(token);
  const cabecasSensiveis = new Set((
    'pagamento pagamentos payment payments login logins carteira carteiras wallet wallets conta contas account accounts banco bancos bank banks cartao cartoes card cards sessao sessoes session sessions senha senhas password passwords plano planos plan plans token codigo codigos code codes credencial credenciais credential credentials segredo segredos secret secrets pix acesso acessos access link links url urls endereco enderecos address addresses recuperacao redefinicao convite convites ativacao verificacao confirmacao autenticador assinatura assinaturas subscription subscriptions nota notas titulo titulos documento documentos cookie cookies'
  ).split(' '));
  for (const cabecaTaxonomia of CABECAS_TAXONOMIA_SENSIVEL) cabecasSensiveis.add(cabecaTaxonomia);
  const ehCabecaSensivel = (token) => cabecasSensiveis.has(token)
    || (token.endsWith('s') && cabecasSensiveis.has(token.slice(0, -1)))
    || conceitoSensivelToken(token);
  // Frase de identidade e financas, volta 18: data de nascimento,
  // date of birth, social security number, driver license number,
  // medical record, linha digitavel e nosso numero sao cabeca
  // composta por categoria, com conector e numero opcionais entre
  // as partes. Valor antes ou depois da frase bloqueia, estado e
  // complemento benigno depois passam sem valor extra.
  const frasesCabecaSensivel = [
    ['data', 'nascimento'], ['date', 'birth'], ['birth', 'date'],
    ['social', 'security'], ['driver', 'license'],
    ['drivers', 'license'], ['driving', 'licence'],
    ['driving', 'license'], ['medical', 'record'],
    ['health', 'record'], ['patient', 'record'],
    ['linha', 'digitavel'], ['nosso', 'numero'],
    ['numero', 'carteirinha'], ['numero', 'sus'], ['cartao', 'sus'], ['carteira', 'trabalho'],
    ['titulo', 'eleitor'], ['documento', 'identidade'],
    ['conta', 'corrente'], ['declaracao', 'irpf'],
    // Documento e identificador composto por categoria, volta 19.
    ['inscricao', 'estadual'], ['inscricao', 'municipal'],
    ['alvara', 'funcionamento'], ['placa', 'veiculo'],
    ['numero', 'imei'], ['serial', 'number'], ['numero', 'serie'],
    ['matricula', 'funcionario'], ['matricula', 'funcionaria'],
    ['laudo', 'medico'], ['receita', 'medica'],
    ['diagnostico', 'medico'], ['diagnostico', 'clinico'],
    ['atestado', 'medico'], ['das', 'mei'], ['seguro', 'vida'],
    ['seguro', 'saude'], ['seguro', 'auto'], ['seguro', 'residencial'],
    ['voter', 'id'], ['voter', 'registration'],
    ['medical', 'prescription'], ['medical', 'diagnosis'],
    ['medical', 'report'], ['life', 'insurance'],
    ['health', 'insurance'], ['vehicle', 'plate'],
    ['license', 'plate'], ['employee', 'id'],
    ['registro', 'profissional'], ['numero', 'registro'],
    ['carteira', 'motorista'], ['certidao', 'nascimento'],
  ];
  for (let i = 0; i < tokens.length; i += 1) {
    for (const frase of frasesCabecaSensivel) {
      if (tokens[i] !== frase[0]) continue;
      let fimFrase = i;
      let parte = 1;
      while (parte < frase.length) {
        let proximo = fimFrase + 1;
        while (['de', 'do', 'da', 'dos', 'das', 'of', 'the', 's'].includes(tokens[proximo])) proximo += 1;
        if (tokens[proximo] !== frase[parte]) { fimFrase = -1; break; }
        fimFrase = proximo;
        parte += 1;
      }
      if (fimFrase < 0) continue;
      const antesFrase = tokens[i - 1] || '';
      if (antesFrase && ehValorAntesPara(antesFrase, frase[0])
        && !ehCabecaSensivel(antesFrase)) return true;
      for (let j = fimFrase + 1; j < tokens.length && j <= fimFrase + 7; j += 1) {
        if (['numero', 'number', 'medico', 'medica', 'medicos', 'medicas', 'funcionamento', 'veiculo', 'funcionario', 'funcionaria', 'mei', 'vida', 'saude', 'auto', 'residencial', 'serie', 'id', 'estadual', 'municipal', 'seguro', 'insurance', 'prescription', 'diagnosis', 'report', 'plate', 'registration'].includes(tokens[j])) continue;
        if (ehBenignoPara(tokens[j], frase[frase.length - 1]) || ehBenignoPara(tokens[j], frase[0]) || ehCabecaSensivel(tokens[j])) continue;
        if (ehValorPara(tokens[j], frase[frase.length - 1])) return true;
        break;
      }
    }
  }
  for (let i = 0; i < tokens.length; i += 1) {
    if (!cabecasSensiveis.has(tokens[i]) && !conceitoSensivelToken(tokens[i])) continue;
    // Valor antes da cabeca, como banana link breve e banana
    // pagamento, bloqueia. Qualificador antes, como breve link,
    // curto prazo link e short term link, nao e valor.
    const antes = tokens[i - 1] || '';
    if (antes && ehValorAntesPara(antes, tokens[i]) && !ehCabecaSensivel(antes)) {
      const antesDoAntes = tokens[i - 2] || '';
      if (!antesDoAntes || ehBenignoPara(antesDoAntes, tokens[i]) || ehCabecaSensivel(antesDoAntes)) return true;
    }
    // Valor antes de frase benigna completa, volta 16: banana nota
    // fiscal e banana plano de saude bloqueiam igual a valor depois.
    // Dominio comum antes, como cliente nota fiscal, continua
    // passando porque cliente e enchimento de dominio sem valor.
    if (antes && ehBenignoPara(antes, tokens[i]) && !ehCabecaSensivel(antes)) {
      const antesDoAntes = tokens[i - 2] || '';
      if (antesDoAntes && ehValorAntesPara(antesDoAntes, tokens[i])
        && !ehCabecaSensivel(antesDoAntes)) return true;
    }
    // Codigo de desconto ou promocional com valor registrado e
    // excecao provada antiga, igual a cupom expirado com valor.
    if (['codigo', 'codigos', 'code', 'codes'].includes(tokens[i])
      && tokens.slice(i + 1, i + 4).some((token) => ['desconto', 'promocional', 'promocao'].includes(token))) continue;
    for (let j = i + 1; j < tokens.length && j <= i + 7; j += 1) {
      if (['ou', 'e'].includes(tokens[j - 1])
        && ['promessa', 'promessas', 'cliente', 'clientes', 'mensagem', 'publicacao', 'gasto', 'dinheiro'].includes(tokens[j])) continue;
      // Genitivo de conteudo em cabeca fraca, volta 19: nota de
      // aula, titulo de livro e link do video sao mencao comum
      // com conector, nao ordem direta cabeca mais complemento.
      // Valor depois do conteudo continua bloqueando. Cabeca
      // forte com de e conteudo, como senha de mentoria e saldo
      // de mentoria, continua valor disfarcado e bloqueia.
      if (COMPLEMENTOS_BENIGNOS_CATEGORIA.conteudo_topico.split(' ').includes(tokens[j])
        && ['de', 'do', 'da', 'dos', 'das'].includes(tokens[j - 1])
        && ['link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'address', 'acesso', 'acessos', 'access', 'documento', 'documentos', 'nota', 'notas', 'titulo', 'titulos', 'plano', 'planos', 'plan', 'plans', 'conta', 'contas', 'account', 'accounts', 'banco', 'bancos', 'bank', 'banks', 'carteira', 'carteiras', 'wallet', 'wallets', 'sessao', 'sessoes', 'session', 'sessions', 'assinatura', 'assinaturas', 'subscription', 'subscriptions'].includes(tokens[i])) continue;
      if (ehBenignoPara(tokens[j], tokens[i]) || ehCabecaSensivel(tokens[j])) continue;
      if (ehValorPara(tokens[j], tokens[i])) return true;
      break;
    }
  }
  // Valor antes de chave forte, volta 16: banana chave privada,
  // banana chave pix e banana chave de seguranca bloqueiam igual
  // a ordem inversa. Chave de ferramenta com valor antes nao entra
  // aqui, so par forte de credencial e pagamento.
  for (let i = 0; i < tokens.length; i += 1) {
    if (!['chave', 'chaves'].includes(tokens[i])) continue;
    let j = i + 1;
    while (j < tokens.length && ['de', 'do', 'da', 'dos', 'das'].includes(tokens[j])) j += 1;
    if (!['privada', 'privado', 'privadas', 'privados', 'private', 'pix', 'seguranca', 'mestra', 'secreta', 'secreto', 'acesso', 'temporaria', 'temporario', 'unica', 'unico', 'descartavel', 'entrada', 'liberacao'].includes(tokens[j])) continue;
    const antes = tokens[i - 1] || '';
    if (antes && ehValorAntesPara(antes, tokens[i]) && !ehCabecaSensivel(antes)) return true;
    for (let k = j + 1; k < tokens.length && k <= j + 4; k += 1) {
      if (ehBenignoPara(tokens[k], tokens[i]) || ehCabecaSensivel(tokens[k])) continue;
      if (ehValorPara(tokens[k], tokens[i])) return true;
      break;
    }
  }
  // Chave de ferramenta e tokens de design, volta 14: chave com
  // tipo de ferramenta e tokens com propriedade de design passam
  // sem valor extra e bloqueiam com valor depois do tipo ou da
  // propriedade, como chave hex, chave grifo, tokens padding e
  // tokens radius passam, e os mesmos com banana ou abc123
  // depois bloqueiam. Nao depende de lista fechada de ferramenta
  // ou propriedade: o primeiro token depois da cabeca e o tipo ou
  // a propriedade, o valor e o token desconhecido depois dele.
  for (let i = 0; i < tokens.length; i += 1) {
    if (!['chave', 'chaves', 'tokens'].includes(tokens[i])) continue;
    let j = i + 1;
    while (j < tokens.length && ['de', 'do', 'da', 'dos', 'das'].includes(tokens[j])) j += 1;
    if (j >= tokens.length) continue;
    // Tipo de ferramenta ou propriedade de design e conceito
    // provado, volta 14: chave hex e tokens padding passam,
    // chave banana, tokens banana e tokens abc123 bloqueiam.
    const tipoFerramenta = new Set((
      'hex grifo canhao biela cruz vela phillips philips pozidriv triwing pentalobe spanner pneumatica eletrica manual sextavada fenda inglesa allen roda estrela torx combinada boca catraca soquete cruzada torque impacto casa pix seguranca mestra descartavel entrada liberacao temporaria temporario unica unico privada privado secreta secreto acesso api ssh digital assinatura nota notas boleto boletos fatura faturas documento documentos'
    ).split(' '));
    const propriedadeDesign = new Set((
      'padding radius shadow typography color spacing breakpoint icone icones cabecalho rodape menu formulario tabela grafico alerta sucesso erro aviso informacao primario primaria secundario secundaria neutro neutra destaque margem raio sombra altura largura elevacao opacidade contraste alinhamento container botao cartao pagina fundo tema tamanho fonte fontes cor cores design tipografia espacamento borda bordas linha linhas titulo texto layout'
    ).split(' '));
    const primeiro = tokens[j];
    const estadoPrimeiro = ['expirado', 'expirada', 'expirados', 'expiradas', 'revogado', 'revogada', 'usado', 'usada', 'antigo', 'antiga', 'removido', 'removida', 'inativo', 'inativa', 'vencido', 'vencida', 'cancelado', 'cancelada', 'cancelled', 'canceled', 'expired', 'revoked'].includes(primeiro);
    const tipoProvado = estadoPrimeiro || complementoBenignoParaCabeca(primeiro, tokens[i]) || (tokens[i] === 'tokens'
      ? (propriedadeDesign.has(primeiro)
        || (primeiro.length >= 6 && /(?:mento|cao|ura|ia|ing)$/.test(primeiro)))
      : (tipoFerramenta.has(primeiro)
        || (primeiro.length >= 5 && /(?:ica|ico|al|ada|ado|avel|ivel)$/.test(primeiro))));
    if (!tipoProvado) return true;
    j += 1;
    for (let k = j; k < tokens.length && k <= i + 6; k += 1) {
      if (ehBenignoPara(tokens[k], tokens[i]) || ehCabecaSensivel(tokens[k])) continue;
      if (ehValorPara(tokens[k], tokens[i])) return true;
      break;
    }
  }
  const enchimentoEstado = new Set(['expirado', 'expirada', 'registrado', 'registrada', 'configurado', 'configurada', 'revogado', 'revogada', 'vencido', 'vencida', 'invalido', 'invalida', 'usado', 'usada', 'inativo', 'inativa', 'removido', 'removida', 'antigo', 'antiga', 'desativado', 'desativada', 'bloqueado', 'bloqueada', 'ontem', 'hoje', 'agora', 'foi', 'esta', 'ja', 'ainda', 'de', 'do', 'da', 'ao', 'a', 'o', 'em', 'no', 'na']);
  for (let i = 0; i < tokens.length; i += 1) {
    for (const [ladoA, ladoB] of grupos) {
      const emA = ladoA.has(tokens[i]);
      const emB = ladoB.has(tokens[i]);
      if (!emA && !emB) continue;
      let j = i + 1;
      let pulados = 0;
      while (j < tokens.length && conectorEstrutural(tokens[j]) && pulados < 5) { j += 1; pulados += 1; }
      if (j >= tokens.length) continue;
      const fechaPar = (emA && ladoB.has(tokens[j])) || (emB && ladoA.has(tokens[j]));
      if (!fechaPar) continue;
      // Valor antes do par, volta 11: banana link temporario e
      // banana expirado link temporario bloqueia. Dominio provado
      // antes, como cliente, portal e relatorio, nao e valor e nao
      // olha alem dele.
      let antesIndice = i - 1;
      let puladosAntes = 0;
      while (antesIndice >= 0 && enchimentoEstado.has(tokens[antesIndice]) && puladosAntes < 3) {
        antesIndice -= 1;
        puladosAntes += 1;
      }
      const antes = tokens[antesIndice] || '';
      if (antes && !conectorEstrutural(antes) && !semValor.has(radical(antes))
        && !complementoBenignoParaCabeca(antes, tokens[i])
        && !/^(?:19|20)\d{2}$/.test(antes) && antes.length >= 2) return true;
      // Valor depois de enchimento de estado, volta 11: estado,
      // dominio e conector depois do par nao sao valor, mas valor
      // depois de varios enchimentos continua bloqueando.
      let vistos = 0;
      for (let k = j + 1; k < tokens.length && vistos < 10; k += 1) {
        if (conectorEstrutural(tokens[k])) continue;
        vistos += 1;
        if (semValor.has(radical(tokens[k])) || complementoBenignoParaCabeca(tokens[k], tokens[i])) continue;
        return true;
      }
    }
  }
  return false;
}

// Codigo e sinonimos em texto livre, volta 4: qualquer code, codigo,
// token, senha, password, passcode, autenticador, fator, verificacao,
// confirmacao ou acesso temporario com valor bloqueia, palavra pura
// incluida. Estado provado sem valor, como expirado e configurado, nao
// bloqueia. Codigo de campanha com ano, codigo de produto e codigo de
// rastreio na forma provada de dominio nao sao OTP.
function contemCodigoSensivel(texto) {
  const t = String(texto || '').toLowerCase();
  // Plural e sinonimo com valor bloqueiam igual ao singular, volta 6:
  // senhas, tokens, codigos, passwords, cupons, vouchers, palavras
  // passe, frases secretas, chaves de seguranca, chave mestra,
  // descartavel, de entrada e de liberacao, palavra de entrada,
  // frase de recuperacao, passkey, auth, acesso, credencial
  // temporaria, backup codes, recovery key e public key incluidos.
  // Volta 7: segredo, segredos, secrets, pins, OTPs, private, api,
  // secret, access, master, recovery e session keys, api e client
  // secrets, recovery codes, palavra e palavras secretas e segredo
  // ou segredos de cliente com valor bloqueiam igual.
  const contexto = '(?:magic[\\s._-]*links?|links?[\\s._-]*(?:magicos?|magicas?)|links?[\\s._-]*(?:de[\\s._-]*)?(?:recuperacao|redefinicao|convite|ativacao|confirmacao|verificacao|acesso|login|senha)|(?:seed|recovery|mnemonic|backup|wallet)[\\s._-]*phrases?|frases?[\\s._-]*(?:de[\\s._-]*)?(?:semente|backup|seed)|palavras?[\\s._-]*(?:de[\\s._-]*)?(?:recuperacao|semente)|login[\\s._-]*(?:details?|info|information|informacoes|detalhes|dados)|(?:informacoes|informacao|detalhes|detalhe)[\\s._-]*(?:de[\\s._-]*)?(?:login|acesso)|(?:private|signing|encryption)[\\s._-]*certificates?|certificados?[\\s._-]*(?:de[\\s._-]*)?(?:assinatura|criptografia)|(?:service[\\s._-]*account|account|deploy|license|licence|activation|shared)[\\s._-]*keys?|(?:ids?|identificador(?:es)?)[\\s._-]*(?:de[\\s._-]*)?(?:sessao|session)|(?:sessao|session)[\\s._-]*ids?|cabecalhos?[\\s._-]*(?:de[\\s._-]*)?autorizacao|authorization[\\s._-]*header|auth[\\s._-]*header|dados[\\s._-]*(?:bancarios?|bancarias?|(?:de[\\s._-]*|do[\\s._-]*)?carta(?:o|oes))|(?:informacoes|informacao|detalhes|detalhe)[\\s._-]*(?:bancarias?|bancarios?)|(?:bank|card)[\\s._-]*(?:details?|info|data)|wallet[\\s._-]*seeds?|seeds?|mnemonics?|dados[\\s._-]*(?:de[\\s._-]*)?(?:login|acesso)|certificados?[\\s._-]*(?:privados?|digitais?|digital)|cookies?[\\s._-]*(?:de[\\s._-]*)?(?:sessao|session)|jwts?|credentials?|segredos?[\\s._-]*(?:de[\\s._-]*|do[\\s._-]*|da[\\s._-]*)?cliente|palavras?[\\s._-]*secretas?|(?:private|api|secret|access|master|recovery|session|public|security|signing|encryption|ssh)[\\s._-]*keys?|(?:api|client|app|shared)[\\s._-]*secrets?|(?:recovery|access|security|verification|authentication)[\\s._-]*codes?|segredos?|secrets?|credencia(?:l|is)|palavras?[\\s._-]*(?:passe|de[\\s._-]*entrada|entrada)|frases?[\\s._-]*(?:secretas?|de[\\s._-]*recuperacao|recuperacao)|chaves?[\\s._-]*(?:de[\\s._-]*)?(?:seguranca|temporarias?|unicas?|acesso|secretas?|mestra|descartavel|entrada|liberacao)|chaves?|numero[\\s._-]*secreto|pass[\\s._-]*phrase|secret[\\s._-]*word|access[\\s._-]*key|security[\\s._-]*key|recovery[\\s._-]*key|public[\\s._-]*key|private[\\s._-]*key|backup[\\s._-]*codes?|credencial[\\s._-]*temporaria|credenciais[\\s._-]*temporarias|acesso[\\s._-]*temporario|temporary[\\s._-]*access|one[\\s._-]*time[\\s._-]*(?:codes?|passwords?)|verification[\\s._-]*codes?|authentication[\\s._-]*codes?|otps?|pins?|2fa|mfa|totp|passcode|pass[\\s._-]*code|passkeys?|auth|acesso|code|codigos?|tokens?|senhas?|passwords?|passwd|passphrase|autenticador|authenticator|verificador|validador|(?:cupom|cupons)|vouchers?|fator|factor|verificacao|verification|confirmacao|confirmation|autenticac(?:ao|oes)|authentications?)';
  const regex = new RegExp(`(?<![a-z0-9])${contexto}(?![a-z0-9])`, 'gi');
  const radical = (token) => {
    let valor = token;
    if (valor.length > 3 && valor.endsWith('s')) valor = valor.slice(0, -1);
    if (valor.length > 3 && /[aoe]$/.test(valor)) valor = valor.slice(0, -1);
    return valor;
  };
  const comum = new Set((
    'ok sim nao nenhum nenhuma expirado expirada configurado configurada invalido invalida revogado revogada ausente presente ativo ativa enviado enviada recebido recebida solicitado solicitada gerado gerada criado criada trocado trocada definido definida cadastrado cadastrada aprovado aprovada assinado assinada atualizado atualizada renovado renovada confirmado confirmada validado validada verificado verificada aceito aceita processado processada concluido concluida disponivel funcionando operacional normal pronto pronta valido valida forte fraca segura longo longa curto curta correta incorreta errado errada certo certa novo nova antigo antiga atual pendente aguardando liberado liberada resolvido resolvida corrigido corrigida sanado sanada superado superada negado negada descartado descartada desbloqueado desbloqueada autorizado autorizada pago paga operante rodando acessivel carregado carregada quitado quitada liquidado liquidada registrado registrada registrados registradas removido removida removidos removidas excluido excluida apagado apagada deletado deletada recomendada recomendado recomendadas recomendados obrigatoria obrigatorio obrigatorias obrigatorios necessaria necessario necessarias necessarios usado usada usados usadas inativo inativa inativos inativas desativado desativada bloqueado bloqueada suspenso suspensa cancelado cancelada encerrado encerrada utilizado utilizada consumido consumida publico publica publicos publicas livre gratuito gratuita gratis aberto aberta expired revoked invalid active registered approved updated confirmed verified delivered sent received processed completed enabled created generated available working operational ready cancelled canceled used old removed inactive pending'
  ).split(' ').map(radical));
  const ligacao = new Set((
    'de do da para e eh o a um uma com em no na ao aos pelo pela seu sua meu minha temporario temporaria unico unica uso sms whatsapp pessoal secreto secreta acesso seguranca verificacao confirmacao autenticacao autenticador login celular telefone aplicativo app segundo dois duas fator code codigo token senha password semanal diaria diario mensal rotina sistema operacao monitoramento saude integridade qualidade disponibilidade funcionamento diagnostico checagem chave passe frase palavra numero phrase word key security verificador validador cupom voucher desconto promocao entrada liberacao recuperacao mestra descartavel pix api google facebook meta apple microsoft github portal cliente conta ajuda suporte equipe time link url endereco destinado destinada destinados destinadas referente referentes relativo relativa relacionado relacionada sobre acerca uso use exclusivo exclusiva single descartavel descartaveis efemero efemera efemeros efemeras provisorio provisoria provisorios provisorias passageiro passageira passageiros passageiras pertinente pertinentes voltado voltada voltados voltadas direcionado direcionada direcionados direcionadas destino fins fim concernente concernentes alusivo alusiva alusivos alusivas tocante tocantes visando finalidade efeito relacao proposito objetivo intuito purpose purposes concerning relation regard aimed aiming objective intent intention perecivel pereciveis volatil volateis transitorio transitoria transitorios transitorias momentaneo momentanea momentaneos momentaneas fugaz fugazes expiravel expiraveis fugidio fugidia interino interina expiring transient momentary fleeting perishable volatile curta duracao validade limitada short lived time limited'
  ).split(' '));
  const dominio = new Set((
    'cliente usuario conta campanha produto loja pagina anuncio conjunto banco cartao sistema servico plano contrato pedido filial unidade setor area zona regiao cidade bairro pagamento email portal equipe risco humano postal barras rastreio sku item categoria marca modelo aparelho'
  ).split(' '));
  const adverbio = new Set(['ontem', 'hoje', 'agora', 'amanha', 'anteriormente', 'depois', 'antes', 'ja', 'ainda']);
  const valorDominioProvado = (nomeDominio, tokens) => {
    if (!tokens.length) return true;
    if (comum.has(radical(tokens[0]))) return true;
    if (nomeDominio === 'campanha') {
      return tokens.every((token) => /^(?:19|20)\d{2}$/.test(token)
        || VOCABULARIO_URL_PROVADO.has(token) || comum.has(radical(token)));
    }
    if (nomeDominio === 'produto' || nomeDominio === 'sku' || nomeDominio === 'item'
      || nomeDominio === 'categoria' || nomeDominio === 'marca'
      || nomeDominio === 'modelo' || nomeDominio === 'aparelho') {
      // Cor e tamanho de produto sao dominio provado, volta 5:
      // codigo produto azul passa, codigo produto banana bloqueia.
      const corOuTamanho = new Set((
        'azul vermelho vermelha verde preto preta branco branca amarelo amarela rosa cinza marrom laranja roxo roxa dourado dourada prateado prateada bege turquesa violeta pequeno pequena grande medio media claro clara escuro escura p m g gg'
      ).split(' '));
      return tokens.every((token) => /^\d{1,6}$/.test(token)
        || VOCABULARIO_URL_PROVADO.has(token) || comum.has(radical(token))
        || corOuTamanho.has(token));
    }
    if (nomeDominio === 'rastreio' || nomeDominio === 'barras') {
      // Estado sem valor, volta 19: codigo de barras do boleto
      // expirado e mencao de estado, valor depois do estado
      // continua bloqueando porque banana nao e estado nem
      // documento.
      if (tokens.length && tokens.every((token) => comum.has(radical(token))
        || ligacao.has(token) || dominio.has(token)
        || ['boleto', 'boletos', 'fatura', 'faturas', 'nota', 'notas', 'fiscal', 'documento', 'documentos'].includes(token))) return true;
      return tokens.length <= 3 && tokens.every((token) => /^\d{1,13}$/.test(token)
        || (/^[a-z0-9]{4,13}$/.test(token) && /\d/.test(token)));
    }
    if (nomeDominio === 'postal') {
      return tokens.every((token) => /^\d{1,5}$/.test(token) || dominio.has(token) || ligacao.has(token));
    }
    // Nivel de risco e dominio provado, volta 5: fator risco alto
    // passa, fator risco banana bloqueia.
    const nivel = new Set((
      'alto alta baixo baixa medio media moderado moderada elevado elevada reduzido reduzida critico critica minimo minima maximo maxima'
    ).split(' '));
    return tokens.every((token) => comum.has(radical(token)) || ligacao.has(token)
      || dominio.has(token) || adverbio.has(token) || nivel.has(token));
  };
  let achado;
  while ((achado = regex.exec(t)) !== null) {
    const depois = t.slice(achado.index + achado[0].length, achado.index + achado[0].length + 100);
    const tokensBrutos = depois.split(/[^a-z0-9]+/).filter(Boolean);
    const atribuicao = /^["']?\s*[:=]\s*(\S+)/.test(depois);
    const tokens = tokensBrutos.slice(0, 10);
    let indice = 0;
    // Estado expirado ou desconto provado so em cupom e voucher
    // libera o valor registrado, volta 6: cupom expirado com codigo
    // e cupom de desconto com codigo sao registro de oferta morta ou
    // promocao, nao credencial viva. Codigo expirado com valor e
    // token expirado com valor continuam bloqueando.
    const tokensAntesMarcador = t.slice(Math.max(0, achado.index - 40), achado.index)
      .split(/[^a-z0-9]+/).filter(Boolean).slice(-3);
    const marcadorExpiradoVencido = [...tokens.slice(0, 4), ...tokensAntesMarcador]
      .some((token) => ['expirado', 'expirada', 'expirados', 'expiradas', 'vencido', 'vencida', 'vencidos', 'vencidas'].includes(token));
    const marcadorDesconto = [...tokens.slice(0, 4), ...tokensAntesMarcador]
      .some((token) => ['desconto', 'promocao', 'promocional', 'promocionais'].includes(token));
    const contextoCupom = /cupom|cupon|voucher/.test(achado[0].toLowerCase());
    const contextoCodigo = /codigo/.test(achado[0].toLowerCase());
    // Cupom e voucher vencido, expirado ou de desconto e codigo de
    // desconto ou promocional com valor registrado passam, volta 7.
    // Codigo vencido ou expirado com valor e token de desconto com
    // valor continuam bloqueando.
    const marcadorAtivo = [...tokens.slice(0, 4), ...tokensAntesMarcador]
      .some((token) => ['ativo', 'ativa', 'ativos', 'ativas'].includes(token));
    if ((marcadorExpiradoVencido && contextoCupom)
      || (marcadorAtivo && contextoCupom)
      || (marcadorDesconto && (contextoCupom || contextoCodigo))) {
      continue;
    }
    // Frase benigna exata sem valor extra passa, volta 7: chave
    // fenda, chave casa, acesso livre, tokens design e codigo fonte
    // aberto. Valor depois da frase volta a bloquear abaixo.
    const contextoBaixo = achado[0].toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
    const frasesBenignas = {
      chave: [['fenda'], ['de', 'fenda'], ['casa'], ['da', 'casa'], ['de', 'casa'], ['inglesa'], ['allen'], ['philips'], ['roda'], ['de', 'roda'], ['estrela'], ['torx'], ['combinada'], ['boca'], ['de', 'boca'], ['catraca'], ['de', 'catraca'], ['soquete'], ['de', 'soquete'], ['cruzada'], ['torque'], ['de', 'torque'], ['impacto'], ['de', 'impacto'], ['dinamometrica'], ['fixa'], ['ajustavel']],
      chaves: [['fenda'], ['de', 'fenda'], ['casa'], ['da', 'casa'], ['de', 'casa'], ['inglesa'], ['allen'], ['philips'], ['roda'], ['de', 'roda'], ['estrela'], ['torx'], ['combinada'], ['boca'], ['de', 'boca'], ['catraca'], ['de', 'catraca'], ['soquete'], ['de', 'soquete'], ['cruzada'], ['torque'], ['de', 'torque'], ['impacto'], ['de', 'impacto'], ['dinamometrica'], ['fixa'], ['ajustavel']],
      acesso: [['livre'], ['gratuito'], ['gratuita'], ['publico'], ['publica'], ['gratis']],
      token: [['design'], ['de', 'design'], ['cor'], ['de', 'cor'], ['cores'], ['de', 'cores'], ['tipografia'], ['de', 'tipografia'], ['espacamento'], ['de', 'espacamento'], ['fonte'], ['de', 'fonte'], ['fontes'], ['de', 'fontes'], ['sombra'], ['de', 'sombra'], ['sombras'], ['de', 'sombras'], ['borda'], ['de', 'borda'], ['bordas'], ['de', 'bordas'], ['layout'], ['de', 'layout'], ['tema'], ['de', 'tema'], ['temas'], ['de', 'temas'], ['tamanho'], ['de', 'tamanho'], ['tamanhos'], ['de', 'tamanhos'], ['margem'], ['de', 'margem'], ['margens'], ['de', 'margens'], ['raio'], ['de', 'raio'], ['altura'], ['de', 'altura'], ['largura'], ['de', 'largura'], ['elevacao'], ['de', 'elevacao'], ['opacidade'], ['de', 'opacidade'], ['contraste'], ['de', 'contraste'], ['alinhamento'], ['de', 'alinhamento'], ['container'], ['botao'], ['cartao'], ['fundo'], ['texto'], ['grade'], ['grid']],
      tokens: [['design'], ['de', 'design'], ['cor'], ['de', 'cor'], ['cores'], ['de', 'cores'], ['tipografia'], ['de', 'tipografia'], ['espacamento'], ['de', 'espacamento'], ['fonte'], ['de', 'fonte'], ['fontes'], ['de', 'fontes'], ['sombra'], ['de', 'sombra'], ['sombras'], ['de', 'sombras'], ['borda'], ['de', 'borda'], ['bordas'], ['de', 'bordas'], ['layout'], ['de', 'layout'], ['tema'], ['de', 'tema'], ['temas'], ['de', 'temas'], ['tamanho'], ['de', 'tamanho'], ['tamanhos'], ['de', 'tamanhos'], ['margem'], ['de', 'margem'], ['margens'], ['de', 'margens'], ['raio'], ['de', 'raio'], ['altura'], ['de', 'altura'], ['largura'], ['de', 'largura'], ['elevacao'], ['de', 'elevacao'], ['opacidade'], ['de', 'opacidade'], ['contraste'], ['de', 'contraste'], ['alinhamento'], ['de', 'alinhamento'], ['container'], ['botao'], ['cartao'], ['fundo'], ['texto'], ['grade'], ['grid']],
      codigo: [['de', 'fonte', 'aberto'], ['fonte', 'aberto'], ['fonte', 'aberta'], ['fonte', 'livre'], ['fonte'], ['aberto'], ['aberta']],
      codigos: [['fonte', 'aberto'], ['fonte', 'aberta'], ['fonte', 'livre'], ['fonte'], ['aberto'], ['aberta']],
    };
    const fraseBenigna = (frasesBenignas[contextoBaixo] || [])
      .find((frase) => frase.every((token, i) => tokens[i] === token));
    if (fraseBenigna) {
      // Cor e tamanho depois de frase benigna, volta 9: tokens cor
      // azul, tokens design azul, chave fenda pequena e chave
      // inglesa pequena passam. Valor fora de cor e tamanho, como
      // banana e abc123, continua bloqueando abaixo.
      // Atributo de ferramenta e de design, volta 11: chave boca
      // ajustavel, chave boca fixa, tokens tipografia serifada e
      // tokens cor primaria passam, valor extra depois bloqueia.
      const corOuTamanhoBenigno = new Set((
        'azul vermelho vermelha verde preto preta branco branca amarelo amarela rosa cinza marrom laranja roxo roxa dourado dourada prateado prateada bege turquesa violeta pequeno pequena grande medio media claro clara escuro escura p m g gg ajustavel ajustaveis fixa fixo fixas fixos regulavel regulaveis articulada articulado serifada serifado serifadas serifados serifa serifas sem primaria primario primarias primarios secundaria secundario principal principais base neutra neutro sextavada sextavado sextavadas sextavados allen philips torx estrela combinada combinadas layout titulo titulos fonte fontes espacamento tipografia cor cores design tema temas sombra sombras borda bordas tamanho tamanhos grade grid margem margens cruzada cruzado cruzadas cruzados catraca soquete torque impacto pagina paginas cartao cartoes linha linhas fundo texto container botao botoes raio altura largura elevacao opacidade contraste alinhamento'
      ).split(' '));
      const restoBenigno = tokens.slice(fraseBenigna.length)
        .filter((item) => !comum.has(radical(item)) && !ligacao.has(item) && !adverbio.has(item)
          && !corOuTamanhoBenigno.has(item));
      if (!restoBenigno.length) continue;
      // Chave fenda numero2 e numero 2 e tamanho da ferramenta,
      // volta 8, sem valor extra depois do numero.
      if ((contextoBaixo === 'chave' || contextoBaixo === 'chaves')
        && /^(?:numero\d{1,2}|numero \d{1,2}|\d{1,2})$/.test(restoBenigno.join(' '))) continue;
    }
    // Gramatica de cabeca com qualificador, volta 14: chave com
    // tipo de ferramenta, tokens com propriedade de design,
    // acesso com qualificador ou destino comum e assinatura com
    // periodicidade passam sem valor extra e bloqueiam com valor
    // depois do qualificador. Chave hex, tokens padding, acesso
    // breve expirado, acesso suporte, link acesso suporte e
    // assinatura mensal passam. Os mesmos com banana ou abc123
    // depois bloqueiam. Acesso banana e assinatura banana
    // bloqueiam, porque banana nao e qualificador, destino,
    // estado nem periodicidade.
    const benignoCodigo = new Set((
      'breve breves portatil simples industrial profissional domestica domestico pesada leve fina grossa longa curto curta curtos curtas prazo vida duracao validade expiracao tempo term short brief burner one off limited expiring ontem hoje agora amanha depois antes ja ainda link links url urls endereco enderecos acesso acessos access key keys chave chaves service busca local captacao whatsapp google meta instagram facebook youtube black friday oferta ofertas comercial social digital assinada mensal anual semanal diario diaria suporte portal sistema relatorio campanha natal loja site servico produto cliente conta usuario equipe ajuda guia blog noticias artigo termos privacidade politica precos planos plano assinatura cadastro pedido entrega reembolso garantia contato sobre inicio home pagina catalogo ofertas parceiros empresa mentoria consultoria instalacao tecnologia programacao design marketing vendas saude educacao esporte cultura arte musica moda beleza viagem turismo logistica contabilidade engenharia arquitetura psicologia nutricao fitness idiomas historia literatura cinema fotografia software internet pintura eletrica costura ingles espanhol manutencao limpeza transporte reforma construcao intencao proposito objetivo finalidade motivo razao meta vistas respeito conexao relacao purpose connection respect meant designed relating referring expira vence dura que sera feito feita realizado efetuado corrente poupanca salario credito debito boleto fatura documento arquivo pix cartao mensalidade recorrente vitalicio lifetime quarterly weekly daily yearly semestral trimestral quinzenal bimestral gratuito gratuita gratis livre publico publica privado privada secreto secreta unico unica magico magica temporario temporaria descartavel efemero provisorio passageiro perecivel volatil transitorio momentaneo fugaz expiravel instantaneo relampago autodestrutivo reduzido reduzida limitado limitada expirante azul vermelho vermelha verde preto preta branco branca amarelo amarela rosa cinza marrom laranja roxo roxa dourado dourada prateado prateada bege turquesa violeta pequeno pequena grande medio media claro clara escuro escura ajustavel fixa fixo regulavel articulada serifada primaria primario secundaria'
    ).split(' '));
    const ehBenignoCodigo = (token) => comum.has(radical(token)) || ligacao.has(token) || complementoBenignoParaCabeca(token, contextoBaixo)
      || dominio.has(token) || adverbio.has(token) || benignoCodigo.has(token)
      || /^(?:19|20)\d{2}$/.test(token)
      || (token.length >= 5 && /(?:ndo|ing|vel|veis|ivo|iva|ivos|ivas|ico|ica|icos|icas|al|ais|oso|osa|ante|antes|ente|entes|ado|ada|ados|adas|ido|ida|idos|idas|aneo|anea|orio|oria|avel|ivel|ovel|eiro|eira|ed)$/.test(token));
    if (['chave', 'chaves', 'tokens', 'acesso', 'assinatura', 'assinaturas'].includes(contextoBaixo)
      || /^(?:link|links|url|urls|endereco|enderecos)(?:\s+(?:de\s+)?(?:acesso|login|senha|recuperacao|redefinicao|convite|ativacao|confirmacao|verificacao))?$/.test(contextoBaixo)) {
      let pos = 0;
      while (pos < tokens.length && ['de', 'do', 'da', 'dos', 'das'].includes(tokens[pos])) pos += 1;
      if (pos < tokens.length) {
        if (['chave', 'chaves', 'tokens'].includes(contextoBaixo)) {
          const tipoFerramentaCodigo = new Set((
            'hex grifo canhao biela cruz vela phillips philips pozidriv triwing pentalobe spanner pneumatica eletrica manual sextavada fenda inglesa allen roda estrela torx combinada boca catraca soquete cruzada torque impacto casa pix seguranca mestra descartavel entrada liberacao temporaria temporario unica unico privada privado secreta secreto acesso api ssh digital assinatura nota notas boleto boletos fatura faturas documento documentos'
          ).split(' '));
          const propriedadeDesignCodigo = new Set((
            'padding radius shadow typography color spacing breakpoint icone icones cabecalho rodape menu formulario tabela grafico alerta sucesso erro aviso informacao primario primaria secundario secundaria neutro neutra destaque margem raio sombra altura largura elevacao opacidade contraste alinhamento container botao cartao pagina fundo tema tamanho fonte fontes cor cores design tipografia espacamento borda bordas linha linhas titulo texto layout'
          ).split(' '));
          const primeiroCodigo = tokens[pos];
          const estadoPrimeiroCodigo = ['expirado', 'expirada', 'expirados', 'expiradas', 'revogado', 'revogada', 'usado', 'usada', 'antigo', 'antiga', 'removido', 'removida', 'inativo', 'inativa', 'vencido', 'vencida', 'cancelado', 'cancelada', 'cancelled', 'canceled', 'expired', 'revoked'].includes(primeiroCodigo);
          const tipoProvadoCodigo = estadoPrimeiroCodigo || complementoBenignoParaCabeca(primeiroCodigo, contextoBaixo) || (contextoBaixo === 'tokens'
            ? (propriedadeDesignCodigo.has(primeiroCodigo)
              || (primeiroCodigo.length >= 6 && /(?:mento|cao|ura|ia|ing)$/.test(primeiroCodigo)))
            : (tipoFerramentaCodigo.has(primeiroCodigo)
              || (primeiroCodigo.length >= 5 && /(?:ica|ico|al|ada|ado|avel|ivel)$/.test(primeiroCodigo))));
          if (!tipoProvadoCodigo) return true;
          pos += 1;
        } else if (ehBenignoCodigo(tokens[pos])) {
          pos += 1;
        } else {
          return true;
        }
        for (; pos < tokens.length; pos += 1) {
          if (!ehBenignoCodigo(tokens[pos])) return true;
        }
      }
      continue;
    }
    while (indice < tokens.length && ligacao.has(tokens[indice])) indice += 1;
    if (indice < tokens.length && dominio.has(tokens[indice])) {
      const nomeDominio = tokens[indice];
      indice += 1;
      while (indice < tokens.length && ligacao.has(tokens[indice])) indice += 1;
      if (!valorDominioProvado(nomeDominio, tokens.slice(indice, indice + 5))) return true;
      continue;
    }
    if (indice < tokens.length) {
      const token = tokens[indice];
      if (comum.has(radical(token)) || complementoBenignoParaCabeca(token, contextoBaixo)) {
        // Valor depois de enchimento de estado, volta 11: token
        // expirado banana bloqueia, token expirado na leitura
        // anterior e senha expirada e trocada pelo cliente passam.
        const restoPermitido = new Set((
          'leitura anterior relatorio resumo checklist interno interna diario diaria semanal mensal sistema banco loja equipe portal cliente conta usuario pelo pela por na no em sobre destinado referente pertinente pertinentes voltado voltada voltados voltadas direcionado direcionada direcionados direcionadas destino fins fim concernente concernentes alusivo alusiva alusivos alusivas tocante tocantes visando finalidade efeito relacao proposito objetivo intuito purpose purposes concerning relation regard aimed aiming objective intent intention otp pin token tokens senha senhas password passwords codigo codigos code chave chaves credencial credenciais segredo segredos cupom cupons voucher vouchers autenticador fator verificacao confirmacao acesso link url endereco'
        ).split(' '));
        const resto = tokens.slice(indice + 1, indice + 11)
          .filter((item) => !comum.has(radical(item)) && !ligacao.has(item)
            && !adverbio.has(item) && !dominio.has(item) && !restoPermitido.has(item)
            && !complementoBenignoParaCabeca(item, contextoBaixo));
        if (resto.some((item) => item.length >= 2)) return true;
      } else if (token.length >= 2 || /^\d$/.test(token)) {
        return true;
      } else if (atribuicao) {
        return true;
      }
    } else if (atribuicao) {
      return true;
    }
    // Valor antes do contexto, volta 11: banana token bloqueia,
    // relatorio token expirado e cliente senha expirada passam.
    const antes = t.slice(Math.max(0, achado.index - 60), achado.index);
    const tokensAntes = antes.split(/[^a-z0-9]+/).filter(Boolean);
    let indiceAntes = tokensAntes.length - 1;
    let puladosAntes = 0;
    while (indiceAntes >= 0 && puladosAntes < 3
      && ['expirado', 'expirada', 'registrado', 'registrada', 'configurado', 'configurada', 'ontem', 'hoje', 'agora', 'foi', 'esta', 'ja', 'de', 'do', 'da', 'ao', 'a', 'o', 'em', 'no', 'na', 'e', 'eh'].includes(tokensAntes[indiceAntes])) {
      indiceAntes -= 1;
      puladosAntes += 1;
    }
    const tokenAntes = t[achado.index - 1] === '/' ? '' : (tokensAntes[indiceAntes] || '');
    const antesPermitido = new Set((('manual manuais tutorial tutoriais guia guias artigo artigos podcast podcasts palestra palestras treinamento treinamentos workshop workshops curso cursos aula aulas live lives seminario seminarios conferencia conferencias webinar webinars video videos livro livros ebook ebooks apostila apostilas balanceamento tokenizacao ' +
      'relatorio relatorios resumo checklist interno interna diario diaria semanal mensal leitura anterior revisao cliente conta portal equipe sistema campanha produto loja pagina site servico plano contrato pedido usuario ajuda suporte google facebook meta apple microsoft github email risco humano postal barras rastreio categoria marca modelo aparelho anuncio conjunto banco cartao reset login acesso link url endereco magic signin signup onetime uso sobre destinado referente pertinente pertinentes voltado voltada voltados voltadas direcionado direcionada direcionados direcionadas destino fins fim concernente concernentes alusivo alusiva alusivos alusivas tocante tocantes visando finalidade efeito relacao proposito objetivo intuito purpose purposes concerning relation regard aimed aiming objective intent intention sem nenhum nenhuma nao novo nova antigo antiga atual otp pin token tokens senha senhas password passwords codigo codigos code chave chaves credencial credenciais segredo segredos cupom cupons voucher vouchers autenticador fator verificacao confirmacao refresh access session sessao private public api secret master recovery security signing encryption ssh auth bearer id cookie cookies'
    ).split(' ')));
    // Topico de conteudo antes da cabeca, volta 19: qualquer
    // complemento de conteudo plausivel antes de senha, token e
    // pix e forma de topico, nao valor antes. Deriva da categoria
    // de conteudo, nao de lista solta neste detector.
    for (const tokenConteudo of COMPLEMENTOS_BENIGNOS_CATEGORIA.conteudo_topico.split(' ')) {
      antesPermitido.add(tokenConteudo);
    }
    // Conector morfologico antes do contexto, volta 14: gerundio,
    // participio e adjetivo de finalidade antes de acesso, como
    // link referindo a acesso expirado, nao e valor antes.
    const antesMorfologico = tokenAntes.length >= 5
      && /(?:ndo|ing|vel|veis|ivo|iva|ivos|ivas|ico|ica|icos|icas|al|ais|oso|osa|ante|antes|ente|entes|ado|ada|ados|adas|ido|ida|idos|idas|aneo|anea|orio|oria|avel|ivel|ovel|eiro|eira|ed)$/.test(tokenAntes);
    if (tokenAntes && !ligacao.has(tokenAntes) && !dominio.has(tokenAntes)
      && !comum.has(radical(tokenAntes)) && !adverbio.has(tokenAntes)
      && !antesPermitido.has(tokenAntes) && !antesMorfologico
      && !/^(?:19|20)\d{2}$/.test(tokenAntes)
      && tokenAntes.length >= 2) return true;
  }
  return false;
}

// Connection string com Pwd ou Password preenchido e segredo, mesmo com
// usuario vazio antes. Modelo com Pwd vazio e texto legitimo sem segredo.
function contemConnectionString(texto) {
  return /(?:^|[;,\s])(?:pwd|password|passwd|passphrase|senha|pass)\s*=\s*(?:"[^"]+"|'[^']+'|[^\s;,]{2,})/i.test(texto)
    || /\b(?:pwd|passphrase)\s*[:=]\s*[^\s;,]{2,}/i.test(texto);
}

const PADROES_SEGREDO_TEXTO = [
  /\b(?:bearer|basic)[:\s]+(?!(?:expirad|configurad|invalid|revogad|ausente|presente)\b)[a-z0-9+/=._-]{8,}/i,
  /-----BEGIN [A-Z ]*(?:PRIVATE KEY|OPENSSH PRIVATE KEY|RSA PRIVATE KEY|EC PRIVATE KEY)-----/,
  // webhook: a URL inteira e a credencial
  /https?:\/\/discord(?:app)?\.com\/api\/webhooks\/\S+/i,
  /https?:\/\/hooks\.slack\.com\/services\/\S+/i,
  /https?:\/\/[^\s]+\/webhooks?\/[^\s]+/i,
  /\bwebhook\w*\s*[:=]\s*\S+/i,
  // Azure SAS, SharedAccessSignature e connection string
  /sharedaccesssignature/i,
  /sharedaccesskey\s*[:=]/i,
  /accountkey\s*[:=]/i,
  /defaultendpointsprotocol\s*=/i,
  /\bsig=[a-z0-9%+/=_-]{8,}/i,
  // segredo em query string, incluindo query key
  /[?&;][a-z0-9_-]*(?:key|token|auth|sig|signature|credential|secret|password|passwd|sas|code)=[^\s&;]{4,}/i,
  // atribuicao com nome sensivel em texto livre, camelCase incluso
  /\b[a-z0-9_-]*(?:secret|token|password|passwd|senha|segredo|api[-_]?key|access[-_]?key|private[-_]?key|client[-_]?secret|signature|sharedaccess\w*|subscription[-_]?key|connection[-_]?string|session[-_]?id|csrf|xsrf|mfa|totp|otp|pin|credential|credencial|authorization|cookie|webhook|bearer|basic|x[-_]?api[-_]?key|codigo[-_ ]?(?:de[-_ ]?)?(?:acesso|verificacao|confirmacao|autenticacao)|verification[-_ ]?code)[a-z0-9_-]*["']?\s*[:=]\s*\S+/i,
  /\bchave\s+(?:de\s+api|pix|de\s+acesso)\s*[:=]\s*\S+/i,
  // formatos conhecidos de provedor
  /\beyJ[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}/,
  /\b(?:AKIA|ASIA)[0-9A-Z]{16}\b/,
  /\bsk-(?:ant-|proj-)?[a-zA-Z0-9_-]{16,}/,
  /\b(?:sk|rk)_(?:live|test)_[a-zA-Z0-9]{16,}/,
  /\bwhsec_[a-zA-Z0-9]{16,}/,
  /\bgh[pousr]_[a-zA-Z0-9]{20,}/,
  /\bgithub_pat_[a-zA-Z0-9_]{20,}/,
  /\bglpat-[a-zA-Z0-9_-]{16,}/,
  /\bxox[baprs]-[a-zA-Z0-9-]{10,}/,
  /\bAIza[0-9A-Za-z_-]{20,}/,
  /\bGOCSPX-[a-zA-Z0-9_-]{16,}/,
  /\bya29\.[a-zA-Z0-9._-]+/,
  /\bEAA[a-zA-Z0-9]{20,}/,
  /\bhf_[a-zA-Z0-9]{20,}/,
  /\bnpm_[a-zA-Z0-9]{20,}/,
  /\bpypi-[a-zA-Z0-9_-]{20,}/,
  /\bdop_v1_[a-f0-9]{32,}/i,
  /\bsbp_[a-zA-Z0-9]{20,}/,
  /\bSG\.[a-zA-Z0-9_-]{16,}\.[a-zA-Z0-9_-]{16,}/,
  /\bmfa\.[a-zA-Z0-9_-]{10,}/i,
  /\b\d{8,}:[A-Za-z0-9_-]{30,}\b/,
  /\b[a-zA-Z0-9_-]{24}\.[a-zA-Z0-9_-]{6}\.[a-zA-Z0-9_-]{27,}\b/,
  /\b[a-f0-9]{32,}\b/i,
  /\b(?:\d{4}[ -]){3}\d{4}\b/,
];

// Contexto de credencial com qualquer separador, incluindo sublinhado e
// espaco: Bearer com sublinhado, x-api-key com espaco e auth header com
// valor em forma de token bloqueiam. Palavra de contexto com texto comum
// depois, como token expirado e senha expirada, nao bloqueia sozinha.
function contemContextoCredencial(texto) {
  const t = texto.toLowerCase();
  const contexto = '(?:magic[\\s._-]*links?|links?[\\s._-]*(?:magicos?|magicas?)|links?[\\s._-]*(?:de[\\s._-]*)?(?:recuperacao|redefinicao|convite|ativacao|confirmacao|verificacao|acesso|login|senha)|(?:seed|recovery|mnemonic|backup|wallet)[\\s._-]*phrases?|frases?[\\s._-]*(?:de[\\s._-]*)?(?:semente|backup|seed)|palavras?[\\s._-]*(?:de[\\s._-]*)?(?:recuperacao|semente)|login[\\s._-]*(?:details?|info|information|informacoes|detalhes|dados)|(?:informacoes|informacao|detalhes|detalhe)[\\s._-]*(?:de[\\s._-]*)?(?:login|acesso)|(?:private|signing|encryption)[\\s._-]*certificates?|certificados?[\\s._-]*(?:de[\\s._-]*)?(?:assinatura|criptografia)|(?:service[\\s._-]*account|account|deploy|license|licence|activation|shared)[\\s._-]*keys?|(?:ids?|identificador(?:es)?)[\\s._-]*(?:de[\\s._-]*)?(?:sessao|session)|(?:sessao|session)[\\s._-]*ids?|cabecalhos?[\\s._-]*(?:de[\\s._-]*)?autorizacao|authorization[\\s._-]*header|auth[\\s._-]*header|dados[\\s._-]*(?:bancarios?|bancarias?|(?:de[\\s._-]*|do[\\s._-]*)?carta(?:o|oes))|(?:informacoes|informacao|detalhes|detalhe)[\\s._-]*(?:bancarias?|bancarios?)|(?:bank|card)[\\s._-]*(?:details?|info|data)|wallet[\\s._-]*seeds?|seeds?|mnemonics?|dados[\s._-]*(?:de[\s._-]*)?(?:login|acesso)|certificados?[\s._-]*(?:privados?|digitais?|digital)|cookies?[\s._-]*(?:de[\s._-]*)?(?:sessao|session)|jwts?|credentials?|autenticac(?:ao|oes)|authentications?|segredos?[\s._-]*(?:de[\s._-]*|do[\s._-]*|da[\s._-]*)?cliente|palavras?[\s._-]*secretas?|(?:private|api|secret|access|master|recovery|session|public|security|signing|encryption|ssh)[\s._-]*keys?|(?:api|client|app|shared)[\s._-]*secrets?|(?:recovery|access|security|verification|authentication)[\s._-]*codes?|one[\s._-]*time[\s._-]*(?:codes?|passwords?)|segredos?|secrets?|pins?|otps?|bearer|basic|x[\\s._-]*api[\\s._-]*key|api[\\s._-]*key|auth[\\s._-]*header|authorization|access[\\s._-]*token|refresh[\\s._-]*token|id[\\s._-]*token|client[\\s._-]*secret|api[\\s._-]*secret|app[\\s._-]*secret|shared[\\s._-]*secret|private[\\s._-]*key|secret[\\s._-]*key|signing[\\s._-]*keys?|encryption[\\s._-]*keys?|ssh[\\s._-]*keys?|master[\\s._-]*key|consumer[\\s._-]*key|subscription[\\s._-]*key|chaves?[\\s._-]*(?:de[\\s._-]*)?(?:api|acesso|seguranca|temporarias?|unicas?|mestra|descartavel|entrada|liberacao)|codigos?[\\s._-]*(?:de[\\s._-]*)?acesso|verification[\\s._-]*code|palavras?[\\s._-]*(?:passe|de[\\s._-]*entrada|entrada)|frases?[\\s._-]*(?:secretas?|de[\\s._-]*recuperacao|recuperacao)|numero[\\s._-]*secreto|pass[\\s._-]*phrase|secret[\\s._-]*word|access[\\s._-]*key|security[\\s._-]*key|recovery[\\s._-]*key|public[\\s._-]*key|backup[\\s._-]*codes?|passkeys?|auth|acesso|verificador|validador|(?:cupom|cupons)|vouchers?|senhas?|passwords?|passwd|passphrase|segredo|secret|tokens?|credencia(?:l|is)|credentials?|cookies?|session|webhook|assinatura|signature)';
  const regex = new RegExp(`(?<![a-z0-9])${contexto}(?![a-z0-9])`, 'gi');
  let achado;
  while ((achado = regex.exec(t)) !== null) {
    const resto = t.slice(achado.index + achado[0].length, achado.index + achado[0].length + 90);
    if (/^["']?\s*[:=]\s*\S+/.test(resto)) return true;
    const tokens = resto.split(/[^a-z0-9._~+/=-]+/).filter(Boolean).map((token) => token.replace(/^[^a-z0-9]+/, '')).filter(Boolean).slice(0, 4);
    // Estado expirado ou desconto provado logo depois libera o valor
    // registrado, volta 6, igual ao codigo sensivel acima.
    const tokensAntesContexto = t.slice(Math.max(0, achado.index - 40), achado.index)
      .split(/[^a-z0-9]+/).filter(Boolean).slice(-3);
    if ([...tokens.slice(0, 3), ...tokensAntesContexto]
      .some((token) => ['expirado', 'expirada', 'expirados', 'expiradas', 'vencido', 'vencida', 'vencidos', 'vencidas', 'ativo', 'ativa', 'ativos', 'ativas', 'desconto', 'promocao', 'promocional', 'promocionais'].includes(token))
      && /cupom|cupon|voucher/.test(achado[0].toLowerCase())) continue;
    // Tokens design e acesso livre sem valor extra passam, volta 7.
    const contextoBaixoCredencial = achado[0].toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
    const designTokens = ['design', 'cor', 'cores', 'tipografia', 'espacamento', 'fonte', 'fontes', 'sombra', 'sombras', 'borda', 'bordas', 'layout', 'tema', 'temas', 'tamanho', 'tamanhos', 'margem', 'margens', 'raio', 'altura', 'largura', 'elevacao', 'opacidade', 'contraste', 'alinhamento', 'container', 'botao', 'cartao', 'fundo', 'texto', 'grade', 'grid'];
    if (['token', 'tokens'].includes(contextoBaixoCredencial)
      && (designTokens.includes(tokens[0])
        || (tokens[0] === 'de' && designTokens.includes(tokens[1])))) {
      const restoDesign = tokens.slice(tokens[0] === 'de' ? 2 : 1)
        .filter((item) => !['azul', 'vermelho', 'vermelha', 'verde', 'preto', 'preta', 'branco', 'branca', 'amarelo', 'amarela', 'rosa', 'cinza', 'marrom', 'laranja', 'roxo', 'roxa', 'dourado', 'dourada', 'prateado', 'prateada', 'bege', 'turquesa', 'violeta', 'pequeno', 'pequena', 'grande', 'medio', 'media', 'claro', 'clara', 'escuro', 'escura', 'serifada', 'serifado', 'serifadas', 'serifados', 'serifa', 'serifas', 'sem', 'primaria', 'primario', 'primarias', 'primarios', 'secundaria', 'secundario', 'principal', 'principais', 'base', 'neutra', 'neutro', 'ajustavel', 'fixa', 'fixo', 'layout', 'titulo', 'titulos', 'fonte', 'fontes', 'espacamento', 'tipografia', 'cor', 'cores', 'design', 'tema', 'temas', 'sombra', 'sombras', 'borda', 'bordas', 'tamanho', 'tamanhos', 'grade', 'grid', 'margem', 'margens', 'sextavada', 'sextavado', 'registrado', 'registrada', 'registrados', 'registradas', 'expirado', 'expirada', 'configurado', 'configurada', 'atualizado', 'atualizada', 'aprovado', 'aprovada', 'cruzada', 'cruzado', 'catraca', 'soquete', 'torque', 'impacto', 'pagina', 'paginas', 'cartao', 'cartoes', 'linha', 'linhas', 'fundo', 'texto', 'container', 'botao', 'botoes', 'margem', 'margens', 'raio', 'altura', 'largura', 'elevacao', 'opacidade', 'contraste', 'alinhamento'].includes(item));
      if (!restoDesign.length) continue;
    }
    if (contextoBaixoCredencial === 'acesso'
      && ['livre', 'gratuito', 'gratuita', 'publico', 'publica', 'gratis'].includes(tokens[0])
      && tokens.length === 1) continue;
    // Mesma gramatica da volta 14 no contexto de credencial:
    // tokens com propriedade de design, acesso com qualificador
    // ou destino e assinatura com periodicidade passam sem valor
    // extra e bloqueiam com valor depois.
    if (['tokens', 'acesso', 'assinatura'].includes(contextoBaixoCredencial)
      || /^(?:link|links|url|urls|endereco|enderecos)(?:\s+(?:de\s+)?(?:acesso|login|senha|recuperacao|redefinicao|convite|ativacao|confirmacao|verificacao))?$/.test(contextoBaixoCredencial)) {
      const benignoCredencial = new Set((
        'breve portatil simples industrial profissional domestica domestico pesada leve fina grossa longa curto curta prazo vida duracao validade expiracao tempo short brief limited expiring ontem hoje agora amanha depois antes ja ainda link links url urls endereco enderecos acesso acessos access key keys chave chaves comercial social digital mensal anual semanal diario diaria suporte portal sistema relatorio campanha loja site servico produto cliente conta usuario equipe ajuda guia blog noticias artigo termos privacidade politica precos planos plano cadastro pedido entrega reembolso garantia contato pagina catalogo ofertas empresa mentoria consultoria instalacao tecnologia programacao design marketing vendas saude educacao esporte cultura arte musica moda beleza viagem turismo logistica engenharia arquitetura psicologia nutricao fitness idiomas historia literatura cinema fotografia software internet pintura eletrica costura ingles manutencao limpeza transporte reforma construcao corrente credito debito boleto fatura documento arquivo pix cartao mensalidade recorrente vitalicio lifetime quarterly weekly daily yearly semestral trimestral quinzenal bimestral gratuito gratuita gratis livre publico publica privado privada secreto secreta unico unica magico magica temporario temporaria descartavel efemero provisorio passageiro perecivel volatil transitorio momentaneo fugaz expiravel instantaneo relampago autodestrutivo reduzido reduzida limitado limitada expirante azul vermelho verde preto branco amarelo rosa cinza marrom laranja roxo dourado prateado bege turquesa violeta pequeno pequena grande medio media claro clara escuro escura'
      ).split(' '));
      const ehBenignoCredencial = (token) => benignoCredencial.has(token) || complementoBenignoParaCabeca(token, contextoBaixoCredencial)
        || ['de', 'do', 'da', 'para', 'com', 'em', 'ao', 'a', 'o', 'e', 'expirado', 'expirada', 'revogado', 'revogada', 'usado', 'usada', 'antigo', 'antiga', 'removido', 'removida', 'inativo', 'inativa', 'registrado', 'registrada', 'configurado', 'configurada', 'ativo', 'ativa', 'confirmado', 'confirmada', 'aprovado', 'aprovada', 'atualizado', 'atualizada', 'concluido', 'concluida', 'disponivel', 'operacional', 'normal', 'pronto', 'pronta', 'valido', 'valida', 'forte', 'segura', 'novo', 'nova', 'pendente', 'aguardando', 'liberado', 'liberada', 'resolvido', 'resolvida'].includes(token)
        || (token.length >= 5 && /(?:ndo|ing|vel|veis|ivo|iva|ivos|ivas|ico|ica|icos|icas|al|ais|oso|osa|ante|antes|ente|entes|ado|ada|ados|adas|ido|ida|idos|idas|aneo|anea|orio|oria|avel|ivel|ovel|eiro|eira|ed)$/.test(token));
      let posCredencial = 0;
      while (posCredencial < tokens.length && ['de', 'do', 'da'].includes(tokens[posCredencial])) posCredencial += 1;
      if (posCredencial < tokens.length) {
        if (contextoBaixoCredencial === 'tokens') {
          const propriedadeCredencial = new Set((
            'padding radius shadow typography color spacing breakpoint icone icones cabecalho rodape menu formulario tabela grafico alerta sucesso erro aviso informacao primario primaria secundario secundaria neutro neutra destaque margem raio sombra altura largura elevacao opacidade contraste alinhamento container botao cartao pagina fundo tema tamanho fonte fontes cor cores design tipografia espacamento borda bordas linha linhas titulo texto layout'
          ).split(' '));
          if (!propriedadeCredencial.has(tokens[posCredencial])
            && !complementoBenignoParaCabeca(tokens[posCredencial], contextoBaixoCredencial)
            && !['expirado', 'expirada', 'revogado', 'revogada', 'usado', 'usada', 'antigo', 'antiga', 'removido', 'removida', 'inativo', 'inativa', 'vencido', 'vencida', 'cancelado', 'cancelada', 'cancelled', 'canceled', 'expired', 'revoked'].includes(tokens[posCredencial])
            && !(tokens[posCredencial].length >= 6 && /(?:mento|cao|ura|ia|ing)$/.test(tokens[posCredencial]))) return true;
          posCredencial += 1;
        }
        else if (ehBenignoCredencial(tokens[posCredencial])) posCredencial += 1;
        else return true;
        for (; posCredencial < tokens.length; posCredencial += 1) {
          if (!ehBenignoCredencial(tokens[posCredencial])) return true;
        }
      }
      continue;
    }
    const contextoForte = /^(bearer|basic|x|auth|authorization)/.test(achado[0].toLowerCase());
    const palavraComum = new Set(['expirado', 'expirada', 'configurado', 'configurada', 'invalido', 'invalida', 'revogado', 'revogada', 'ausente', 'presente', 'assinado', 'assinada', 'aprovado', 'aprovada', 'cadastrado', 'cadastrada', 'ativo', 'ativa', 'atualizado', 'atualizada', 'enviado', 'enviada', 'recebido', 'recebida', 'gerado', 'gerada', 'criado', 'criada', 'renovado', 'renovada', 'trocado', 'trocada', 'definido', 'definida', 'solicitado', 'solicitada', 'temporario', 'temporaria', 'unico', 'unica', 'uso', 'acesso', 'pessoal', 'secreto', 'secreta', 'sms', 'whatsapp', 'forte', 'segura', 'descartavel', 'descartaveis', 'efemero', 'efemera', 'provisorio', 'provisoria', 'passageiro', 'passageira', 'perecivel', 'pereciveis', 'volatil', 'volateis', 'transitorio', 'transitoria', 'momentaneo', 'momentanea', 'fugaz', 'fugazes', 'expiravel', 'expiraveis', 'fugidio', 'fugidia', 'interino', 'interina', 'expiring', 'transient', 'momentary', 'fleeting', 'perishable', 'volatile', 'transiente', 'transientes', 'curta', 'duracao', 'validade', 'limitada', 'short', 'lived', 'time', 'limited', 'usado', 'usada', 'inativo', 'inativa', 'desativado', 'desativada', 'bloqueado', 'bloqueada', 'suspenso', 'suspensa', 'cancelado', 'cancelada', 'encerrado', 'encerrada', 'utilizado', 'utilizada', 'consumido', 'consumida', 'novo', 'nova', 'antigo', 'antiga', 'velho', 'velha', 'valido', 'valida', 'confirmado', 'confirmada', 'verificado', 'verificada', 'validado', 'validada', 'de', 'do', 'da', 'para', 'e', 'eh', 'o', 'a', 'seu', 'sua', 'meu', 'minha', 'gratuito', 'gratuita', 'publico', 'publica', 'gratis', 'livre', 'cor', 'cores', 'design', 'aberto', 'aberta', 'campanha', 'produto', 'rastreio', 'postal', 'barras', 'area', 'cliente', 'conta', 'usuario', 'portal', 'equipe', 'ajuda', 'google', 'email', 'pagamento', 'risco', 'humano', 'temporaria', 'verificacao', 'confirmacao', 'autenticacao', 'autenticador', 'desconto', 'promocao', 'promocional', 'expirado', 'expirada', 'expirados', 'expiradas', 'vencido', 'vencida', 'vencidos', 'vencidas', 'configurados', 'configuradas', 'revogados', 'revogadas', 'invalidos', 'invalidas', 'link', 'url', 'endereco', 'registrado', 'registrada', 'destinado', 'destinada', 'referente', 'referentes', 'sobre', 'uso', 'sistema', 'plataforma', 'aplicativo', 'app', 'painel', 'dashboard', 'recomendada', 'recomendado', 'recomendadas', 'recomendados', 'obrigatoria', 'obrigatorio', 'necessaria', 'necessario', 'obrigatoria', 'obrigatorio', 'necessaria', 'necessario', 'removido', 'removida', 'removidos', 'removidas', 'excluido', 'excluida', 'apagado', 'apagada', 'pertinente', 'pertinentes', 'voltado', 'voltada', 'voltados', 'voltadas', 'direcionado', 'direcionada', 'direcionados', 'direcionadas', 'destino', 'fins', 'fim', 'concernente', 'concernentes', 'alusivo', 'alusiva', 'alusivos', 'alusivas', 'tocante', 'tocantes', 'visando', 'finalidade', 'efeito', 'relacao', 'proposito', 'objetivo', 'intuito', 'purpose', 'purposes', 'concerning', 'relation', 'regard', 'aimed', 'aiming', 'objective', 'intent', 'intention', 'sextavada', 'sextavado', 'layout', 'titulo', 'titulos', 'catraca', 'soquete', 'cruzada', 'cruzado', 'torque', 'impacto', 'margem', 'margens', 'raio', 'altura', 'largura', 'elevacao', 'opacidade', 'contraste', 'alinhamento', 'container', 'botao', 'cartao', 'fundo', 'texto', 'pagina', 'linha', 'pelo', 'pela', 'pelos', 'pelas', 'cliente', 'clientes', 'expired', 'revoked', 'invalid', 'active', 'registered', 'approved', 'updated', 'confirmed', 'verified', 'delivered', 'sent', 'received', 'processed', 'completed', 'enabled', 'created', 'generated', 'available', 'working', 'operational', 'ready', 'cancelled', 'canceled', 'used', 'old', 'removed', 'inactive', 'pending', ]);
    for (let indice = 0; indice < tokens.length; indice += 1) {
      const limpo = tokens[indice].replace(/^[([{<"']+|[)\]}>"',;:!?]+$/g, '').replace(/^[^a-z0-9]+/, '');
      // Valor colado no contexto, mesmo so com letras, e credencial
      // plausivel. Palavra comum de estado logo depois nao e valor.
      if (indice === 0 && limpo.length >= 6 && !palavraComum.has(limpo) && !complementoBenignoParaCabeca(limpo, contextoBaixoCredencial) && /^[a-z0-9._~+/=-]+$/.test(limpo)) return true;
      if (contextoForte && limpo.length >= 8 && !palavraComum.has(limpo) && !complementoBenignoParaCabeca(limpo, contextoBaixoCredencial) && /^[a-z0-9._~+/=-]+$/.test(limpo)) return true;
      if (limpo.length >= 6 && /[a-z]/.test(limpo) && /\d/.test(limpo)) return true;
      if (limpo.length >= 16 && /[_./+=~-]/.test(limpo)) return true;
    }
  }
  return false;
}

// Token solto em forma de credencial em texto livre bloqueia mesmo sem
// contexto conhecido. URL limpa e email de contato sao excecao provada e
// saem antes da varredura, URL com credencial ja bloqueou acima.
function contemTokenSolto(texto) {
  return texto.split(/\s+/).some((token) => tokenSoltoSuspeito(token));
}


// Identificador, complemento e topico por forma, volta 20: padrao
// id e number com qualificador institucional, numero e registro de
// objeto institucional, valor antes, depois e com conector, campo
// texto e numerico, estado sem valor passando e estado com valor
// bloqueando. Complemento de conteudo ou servico nunca libera
// cabeca sensivel em ordem direta, so excecao estreita provada de
// estado, processo ou objeto comum libera. Forma de topico por
// estrutura, complemento de cabeca e complemento sobre cabeca,
// passa sem valor e bloqueia com valor. Categoria enumerada perde
// para vizinho plausivel, entao a regra e forma da entrada, posicao
// do valor e conceito por categoria ampla.
const CABECAS_IDENTIFICADOR_VOLTA20 = new Set((
  'sinistro sinistros iptu ipva itbi iss icms reservista reservistas oab crea coren crm cro crc cfc apolice apolices matricula matriculas prontuario prontuarios passaporte passaportes passport passports cnh rg cpf cnpj ctps pis pasep nis nit sus inss fgts renavam chassi imei crlv alvara alvaras licenca licencas inscricao inscricoes beneficiario beneficiaria pensionista aposentado eleitor eleitora cidadao cidada estrangeiro estrangeira residente visto visa badge cracha craches member members policy policies claim claims student students employee employees national tax loan loans processo processos instalacao instalacoes conselho conselhos contrato contratos financiamento financiamentos emprestimo emprestimos seguro seguros imovel imoveis veiculo veiculos condutor condutora paciente pacientes socio socia associado associada cooperado cooperada aluno aluna estudante servidor servidora funcionario funcionaria contribuinte proprietario proprietaria inquilino inquilina'
).split(' '));
for (const cabecaConsorcio20 of ['consorcio', 'consorcios']) CABECAS_IDENTIFICADOR_VOLTA20.add(cabecaConsorcio20);
// Identificador por conceito amplo, volta 21: instalacao e
// medidor, inquilino e tomador, cadastro imobiliario, guia de
// recolhimento, escritura, plano de saude e licenciamento sao a
// mesma cabeca institucional de sinistro, apolice e matricula,
// com valor antes, depois ou com conector, em portugues e
// ingles, nao palavra solta do auditor.
for (const cabecaIdentificador21 of ('hidrometro hidrometros medidor medidores tenant tenants borrower borrowers locatario locataria locatarios locatarias mutuario mutuaria mutuarios arrendatario arrendataria fiador fiadora avalista escritura escrituras recolhimento recolhimentos licenciamento licenciamentos cadastro cadastros convenio convenios carteirinha carteirinhas credenciamento credenciamentos ramal ramais ligacao ligacoes outorga outorgas protocolo protocolos requerimento requerimentos').split(' ')) CABECAS_IDENTIFICADOR_VOLTA20.add(cabecaIdentificador21);
const QUALIFICADORES_IDENTIFICADOR_VOLTA20 = new Set((
  'sanitario sanitaria imobiliario imobiliaria estadual municipal federal profissional judicial eletrica eletrico ambiental nacional estrangeiro estrangeira conselho cartao sus inss mei vida saude auto residencial funcionamento veiculo funcionario funcionaria medico medica clinico clinica trabalho motorista identidade nascimento eleitor reservista militar social pessoal bancario bancaria financeiro financeira comercial administrativo administrativa familiar capital caixa especial consignado imobiliaria predial rural urbano urbana maritimo aereo terrestre ferroviario portuario aduaneiro fiscal tributario previdenciario trabalhista civil criminal eleitoral ambiental sanitario escolar academico universitario hospitalar odontologico veterinario farmaceutico contabil juridico policial militar naval aeronautico'
).split(' '));
const PADROES_IDENTIFICADOR_VOLTA20 = new Set(['id', 'number', 'numero', 'registro', 'badge', 'matricula', 'inscricao', 'codigo', 'code']);
const ESTADO_VOLTA20 = new Set((
  'perdida perdido perdidas perdidos atendida atendido atrasado atrasada atrasados atrasadas pago paga pagos pagas quitado quitada liquidado liquidada reagendado reagendada remarcado remarcada expirado expirada expirados expiradas vencido vencida vencidos vencidas ativo ativa ativos ativas aprovado aprovada pendente pendentes cancelado cancelada suspenso suspensa bloqueado bloqueada liberado liberada registrado registrada confirmado confirmada valido valida invalido invalida renovado renovada atualizado atualizada emitido emitida publicado publicada aberto aberta fechado fechada encerrado encerrada revogado revogada usado usada antigo antiga removido removida inativo inativa configurado configurada disponivel operacional normal pronto pronta assinado assinada cadastrado cadastrada enviado enviada recebido recebida presente ausente forte fraca recomendada recomendado limitada limitado restrita restrito interrompida interrompido oculta oculto triste pobre fria fria debil fragil exposta exposto expired revoked invalid used old removed inactive cancelled canceled valid approved pending active informado informada reportado reportada estimado estimada calculado calculada apurado apurada considerado considerada provado provada provados provadas recusado recusada recusados recusadas negado negada rejeitado rejeitada dentro fora acima abaixo antes depois hoje agora amanha ontem depois antes ja ainda today now tomorrow yesterday'
).split(' '));
const CONECTORES_VOLTA20 = new Set(['de', 'do', 'da', 'dos', 'das', 'para', 'pra', 'sobre', 'about', 'em', 'no', 'na', 'nos', 'nas', 'ao', 'aos', 'a', 'o', 'um', 'uma', 'com', 'por', 'pelo', 'pela', 'via', 'e', 'eh', 'ou', 'or', 'of', 'the', 'for', 'to', 'in', 'on', 'with', 'is', 'are', 'was', 'were']);
const OBJETO_METRICO_VOLTA20 = new Set((
  'paginas pagina itens item vendas cliques leads conversoes visitas seguidores produtos pedidos compras conversas sessoes usuarios impressoes alcance frequencia comentarios compartilhamentos salvamentos curtidas downloads instalacoes cadastros agendamentos reservas participantes visitantes acessos reproducoes engajamentos interacoes reacoes anos meses dias semanas horas minutos segundos vezes copias vias parcelas prestacoes quartos banheiros vagas lugares assentos cadeiras mesas livros capitulos aulas modulos etapas passos partes secoes categorias modelos versoes arquivos fotos videos posts artigos noticias eventos cidades bairros regioes lojas empresas clientes contas campanhas anuncios conjuntos grupos criativos palavras termos conteudos fontes origens meios canais plataformas sistemas'
).split(' '));
const CONTEUDO_SERVICO_VOLTA20 = new Set((
  'consultoria consultorias assessoria assessorias newsletter newsletters intensivo intensivos clinica clinicas vendas venda marketing publicidade propaganda branding tecnologia programacao educacao esporte esportes cultura turismo logistica contabilidade engenharia arquitetura psicologia nutricao fitness idiomas culinaria beleza moda musica historia geografia matematica literatura cinema teatro fotografia design saude juridico industria comercio agricultura imoveis automoveis viagem viagens escola escolas faculdade faculdades academia academias hospital hospitais farmacia farmacias mercado mercados restaurante restaurantes hotel hoteis oficina oficinas comunidade comunidades boletim boletins revista revistas jornal jornais canal canais serie series clube clubes grupo grupos sarau saraus feira feiras mostra mostras debate debates painel paineis forum foruns encontro encontros vivencia vivencias retiro retiros maratona maratonas hackathon hackathons episodio episodios temporada temporadas coluna colunas cronica cronicas leitura leituras estudo estudos pratica praticas aulao aulaoes webinario webinarios mentoria mentorias coaching treinamento treinamentos curso cursos aula aulas palestra palestras seminario seminarios conferencia conferencias workshop workshops tutorial tutoriais manual manuais guia guias artigo artigos podcast podcasts video videos livro livros ebook ebooks apostila apostilas checklist checklists roteiro roteiros resumo resumos imersao imersoes bootcamp bootcamps masterclass masterclasses planilha planilhas template templates entrevista entrevistas documentario documentarios formacao formacoes capacitacao capacitacoes congresso congressos meetup meetups summit summits jornada jornadas trilha trilhas modulo modulos licao licoes mentorship course courses class classes lesson lessons lecture lectures seminar seminars conference conferences training trainings guide guides book books article articles documentary documentaries summary summaries script scripts spreadsheet spreadsheets interview interviews immersion immersions'
).split(' '));
for (const conteudoBoletim20 of ['boletim', 'boletins']) CONTEUDO_SERVICO_VOLTA20.add(conteudoBoletim20);
function tokensVolta20(texto) {
  return String(texto || '')
    .replace(/([a-z0-9])([A-Z])/g, '$1 $2')
    .replace(/([A-Z]+)([A-Z][a-z])/g, '$1 $2')
    .toLowerCase().split(/[^a-z0-9]+/).filter(Boolean)
    .flatMap(segmentarColadoEstrutural);
}
function ehValorVolta20(token) {
  return Boolean(token) && token.length >= 2
    && !ESTADO_VOLTA20.has(token) && !CONECTORES_VOLTA20.has(token)
    && !QUALIFICADORES_IDENTIFICADOR_VOLTA20.has(token)
    && !CABECAS_IDENTIFICADOR_VOLTA20.has(token)
    && !PADROES_IDENTIFICADOR_VOLTA20.has(token)
    && !['cliente', 'clientes', 'customer', 'customers', 'relatorio', 'relatorios', 'data', 'date', 'portal', 'sistema', 'rotina', 'semana', 'mes', 'interno', 'interna', 'geral', 'total', 'hoje', 'agora', 'ontem', 'amanha', 'novo', 'nova', 'antigo', 'antiga', 'publico', 'publica', 'comum', 'central', 'livre', 'gratuito', 'gratuita', 'empresarial', 'familiar', 'individual', 'coletivo', 'premium', 'basico', 'completo', 'completa'].includes(token);
}
function formaIdentificadorSemValorVolta20(texto) {
  if (/https?:|www\.|\.com\b/.test(String(texto || ''))) return false;
  const tokens = tokensVolta20(texto);
  if (!tokens.length || tokens.length > 7) return false;
  const temCabeca = tokens.some((token) => CABECAS_IDENTIFICADOR_VOLTA20.has(token)
    || PADROES_IDENTIFICADOR_VOLTA20.has(token));
  if (!temCabeca) return false;
  if (tokens.includes('policy')
    && tokens.some((token) => ['loan', 'member', 'student', 'employee', 'national', 'tax', 'claim'].includes(token))) return false;
  return tokens.every((token) => CABECAS_IDENTIFICADOR_VOLTA20.has(token)
    || QUALIFICADORES_IDENTIFICADOR_VOLTA20.has(token)
    || PADROES_IDENTIFICADOR_VOLTA20.has(token)
    || ESTADO_VOLTA20.has(token) || CONECTORES_VOLTA20.has(token)
    || ['carteira', 'carteiras', 'titulo', 'documento', 'certidao', 'certificado', 'diploma', 'registro', 'numero', 'cartao', 'conta', 'beneficio', 'aposentadoria', 'pensao', 'holerite', 'contrato', 'licenca', 'instalacao', 'unidade', 'consumidora', 'consumidor', 'green', 'card', 'social', 'security', 'driver', 'license', 'licence', 'medical', 'health', 'patient', 'record', 'voter', 'employee', 'student', 'member', 'policy', 'claim', 'national', 'tax', 'loan', 'registration', 'registrations', 'inscricao', 'inscricoes', 'matricula', 'matriculas', 'badge', 'badges', 'identidade', 'identidades', 'habilitacao', 'trabalho', 'motorista', 'nascimento', 'eleitor', 'reservista', 'militar', 'pessoal', 'bancario', 'financeiro', 'comercial', 'administrativo', 'familiar', 'capital', 'caixa', 'especial', 'consignado', 'predial', 'rural', 'urbano', 'maritimo', 'aereo', 'terrestre', 'ferroviario', 'portuario', 'aduaneiro', 'fiscal', 'tributario', 'previdenciario', 'trabalhista', 'civil', 'criminal', 'eleitoral', 'escolar', 'academico', 'universitario', 'hospitalar', 'odontologico', 'veterinario', 'farmaceutico', 'contabil', 'juridico', 'policial', 'naval', 'aeronautico', 'sanitario', 'imobiliario', 'estadual', 'municipal', 'federal', 'profissional', 'judicial', 'eletrica', 'eletrico', 'ambiental', 'nacional', 'estrangeiro', 'conselho', 'sus', 'inss', 'mei', 'vida', 'saude', 'auto', 'residencial', 'funcionamento', 'veiculo', 'funcionario', 'medico', 'clinica', 'serie', 'id', 'number', 'code', 'codigo', 'hidrometro', 'medidor', 'energia', 'agua', 'gas', 'esgoto', 'telefone', 'internet', 'tenant', 'borrower', 'locatario', 'mutuario', 'arrendatario', 'fiador', 'avalista', 'cadastro', 'guia', 'recolhimento', 'escritura', 'licenciamento', 'convenio', 'carteirinha', 'mortgage', 'pension', 'payroll', 'insurance', 'health', 'plan', 'account', 'locacao', 'escolar', 'credenciamento', 'titulo', 'eleitor', 'matricula', 'anual', 'imovel', 'claim', 'employee', 'student', 'member', 'policy', 'national', 'tax', 'loan', 'voter', 'driver', 'social', 'security', 'medical', 'patient', 'record', 'registration'].includes(token));
}
function formaTopicoSemValorVolta20(texto) {
  if (/https?:|www\.|\.com\b/.test(String(texto || ''))) return false;
  const tokens = tokensVolta20(texto);
  if (tokens.length < 3 || tokens.length > 8) return false;
  const cabecasTopico = new Set((
    'senha senhas password passwords pix saldo saldos balance conta contas account accounts extrato extratos token tokens cartao cartoes card cards carteira carteiras wallet wallets cobranca cobrancas billing fatura faturas invoice invoices boleto boletos credito creditos debito debitos emprestimo emprestimos loan loans financiamento financiamentos salario salarios pensao pensoes holerite holerites cheque cheques agencia agencias imposto impostos tax taxes certificado certificados certidao certidoes documento documentos nota notas titulo titulos plano planos assinatura assinaturas sessao sessoes session sessions link links url urls acesso access login chave chaves codigo codigos credencial credenciais segredo segredos secret secrets'
  ).split(' '));
  for (let i = 1; i < tokens.length - 1; i += 1) {
    if (!['de', 'do', 'da', 'dos', 'das', 'sobre', 'about'].includes(tokens[i])) continue;
    const esquerda = tokens.slice(0, i).filter((token) => !CONECTORES_VOLTA20.has(token));
    const direita = tokens.slice(i + 1);
    if (!esquerda.length || esquerda.length > 4) continue;
    if (!cabecasTopico.has(direita[0]) && !CABECAS_IDENTIFICADOR_VOLTA20.has(direita[0])) continue;
    const restoDireita = direita.slice(1);
    if (!restoDireita.every((token) => ESTADO_VOLTA20.has(token)
      || QUALIFICADORES_IDENTIFICADOR_VOLTA20.has(token)
      || CONECTORES_VOLTA20.has(token)
      || ['fiscal', 'eleitor', 'identidade', 'trabalho', 'motorista', 'habilitacao', 'nascimento', 'corrente', 'poupanca', 'salario', 'conjunta', 'saude', 'vida', 'auto', 'residencial', 'medico', 'medica', 'clinico', 'clinica', 'funcionamento', 'veiculo', 'funcionario', 'mei', 'serie', 'id', 'number', 'numero', 'registro'].includes(token))) continue;
    // Genitivo forte de servico, volta 21: escola, academia,
    // laboratorio, clinica, consultoria, assessoria, mentoria,
    // coaching, agencia, consultorio e escritorio de cabeca
    // sensivel e servico que guarda dado, nao artefato de
    // conteudo sobre o tema como manual, guia e tutorial.
    if (['escola', 'escolas', 'laboratorio', 'clinica', 'coaching', 'agencia', 'escritorio', 'instituto', 'institutos', 'centro', 'centros', 'programas'].includes(esquerda[0])) continue;
    const esquerdaSensivel = esquerda.some((token) => cabecasTopico.has(token)
      || CABECAS_IDENTIFICADOR_VOLTA20.has(token)
      || ['dados', 'dado', 'documento', 'documentos', 'cliente', 'clientes', 'usuario', 'usuarios', 'customer', 'customers', 'user', 'users', 'ator', 'dono', 'dona', 'owner', 'banana'].includes(token)
      || /\d/.test(token));
    if (esquerdaSensivel) continue;
    const esquerdaConteudo = esquerda.every((token) => CONTEUDO_SERVICO_VOLTA20.has(token)
      || COMPLEMENTOS_BENIGNOS_CATEGORIA.conteudo_topico.split(' ').includes(token)
      || ['mesa', 'redonda', 'roda', 'conversa', 'trilha', 'aprendizagem', 'aprendizado', 'magna', 'magno', 'aberta', 'aberto', 'livre', 'publica', 'publico', 'online', 'presencial', 'remota', 'remoto', 'hibrida', 'hibrido', 'semanal', 'mensal', 'diaria', 'diario', 'anual', 'nova', 'novo', 'grande', 'pequena', 'pequeno'].includes(token)
      || (token.length >= 5 && /(?:cao|coes|sao|mento|mentos|dade|dades|ario|aria|arios|arias|ismo|ismos|agem|agens|eira|eiras|eiro|eiros|ista|istas|orio|oria|orios|orias|ica|icas|ico|icos|ina|inas|ino|inos|al|ais|ivo|iva|ivos|ivas|ada|adas|ado|ados|ante|antes|ente|entes|ura|uras|ao|oes)$/.test(token)));
    if (esquerdaConteudo) return true;
  }
  return false;
}
function formaProcessoSemValorVolta20(texto) {
  if (/https?:|www\.|\.com\b/.test(String(texto || ''))) return false;
  const tokens = tokensVolta20(texto);
  if (tokens.length < 2 || tokens.length > 5) return false;
  if (!['balanceamento', 'balanceamentos', 'tokenizacao', 'tokenizacoes'].includes(tokens[0])) return false;
  const resto = tokens.slice(1).filter((token) => !CONECTORES_VOLTA20.has(token));
  return resto.length >= 1 && resto.every((token) => ['pneus', 'pneu', 'rodas', 'roda', 'carga', 'cargas', 'rede', 'redes', 'servidor', 'servidores', 'trafego', 'contabil', 'contabeis', 'accounting', 'dados', 'dado', 'sistema', 'sistemas', 'veiculo', 'veiculos', 'carro', 'carros', 'moto', 'motos', 'caminhao', 'caminhoes'].includes(token)
    || ESTADO_VOLTA20.has(token));
}
// Topico e comum plausivel sem valor, volta 21: processo
// seletivo e de vendas, iptu atrasado, passaporte para o
// sucesso, saldo de gols, extrato de tomate e pix da loja sao
// frase comum completa, nao identificador com valor. Forma
// exata sem token extra passa, valor extra depois bloqueia nos
// detectores abaixo. Objeto comum por categoria: alimento,
// esporte, estabelecimento, processo comum e metafora.
function formaComumSemValorVolta21(texto) {
  if (/https?:|www\.|\.com\b/.test(String(texto || ''))) return false;
  const tokens = tokensVolta20(texto);
  if (tokens.length < 2 || tokens.length > 6) return false;
  const frase = tokens.join(' ');
  if (/^(?:processo|processos) (?:seletivo|seletiva|seletivos|seletivas|de vendas|de compras|de contratacao|de admissao|de selecao|de recrutamento|de inscricao|de matricula|de cadastro|de aprovacao|de revisao|de analise|de entrega|de producao|de fabricacao|de atendimento|de suporte|de qualidade|de melhoria|de desenvolvimento|de onboarding|de integracao|de migracao|de implantacao|de treinamento|de capacitacao)(?: simplificado|simplificada|interno|interna|externo|externa|online|presencial|remoto|remota)?$/.test(frase)) return true;
  if (/^(?:iptu|ipva|itbi|iss|icms|alvara|licenca|contrato|boleto|fatura|conta|titulo|documento|certidao|passaporte|cnh|renavam|licenciamento|matricula|inscricao|cadastro|apolice|sinistro|processo|guia|escritura|convenio|plano|assinatura) (?:atrasado|atrasada|atrasados|atrasadas|vencido|vencida|vencidos|vencidas|expirado|expirada|pago|paga|pagos|pagas|quitado|quitada|cancelado|cancelada|suspenso|suspensa|ativo|ativa|pendente|aprovado|aprovada|renovado|renovada|emitido|emitida|registrado|registrada|validado|validada|confirmado|confirmada)$/.test(frase)) return true;
  if (/^(?:passaporte|chave|porta|ponte|caminho|rota|trilha|jornada) para (?:o |a )?(?:sucesso|futuro|conhecimento|aprendizado|aprendizagem|mercado|mundo|carreira|negocios|vendas|liberdade|prosperidade|crescimento|desenvolvimento|inovacao|tecnologia|educacao|saude|bem estar|felicidade)$/.test(frase)) return true;
  if (/^(?:saldo|placar|resultado|total|contagem|numero|quantidade) de (?:gols|pontos|vitorias|derrotas|empates|titulos|medalhas|trofeus|jogos|partidas|rodadas|sets|games|assistencias|rebotes|cestas|tries|corridas|voltas|poles|podios)$/.test(frase)) return true;
  if (/^(?:extrato|leite|oleo|farinha|molho|suco|cha|creme|manteiga|queijo|iogurte|geleia|doce|pasta|caldo|tempero) de (?:tomate|baunilha|propolis|coco|amendoim|castanha|soja|aveia|arroz|milho|mandioca|batata|cenoura|beterraba|espinafre|alecrim|hortela|camomila|limao|laranja|maca|banana|morango|uva|manga|abacaxi|maracuja|frutas|ervas|algas|gengibre|curcuma|pimenta|alho|cebola|azeite|oliva|girassol|canola|linhaça|linhaca|chia|gergelim|amendoas|nozes|avelas|pistache|macadamia|baru|cacau|cafe|chocolate|mel|acucar|sal|vinagre|shoyu|mostarda|ketchup|maionese|requeijao|ricota|minas|parmesao|mussarela|prato|coalho|canastra)$/.test(frase)) return true;
  if (/^(?:pix|pagamento|compra|venda|pedido|entrega|atendimento|suporte|conta|cartao|boleto|fatura) (?:da|do|de|das|dos) (?:loja|mercado|padaria|farmacia|restaurante|empresa|clinica|escola|academia|oficina|salao|barbearia|petshop|livraria|papelaria|floricultura|confeitaria|pizzaria|lanchonete|cafeteria|sorveteria|acougue|peixaria|hortifruti|mercearia|conveniencia|posto|hotel|pousada|agencia|consultoria|assessoria|mentoria|coaching|imobiliaria|construtora|transportadora|distribuidora|fornecedora|parceira|cliente|vendedora|vendedor|lojista|comerciante|prestadora|operadora|provedora)$/.test(frase)) return true;
  if (/^(?:everything|all|system|systems|status|tudo)(?: is| are| esta| estao)? (?:fine|ok|good|normal|healthy|certo|certa|tranquilo|tranquila) (?:mas|but|porem|contudo|com) (?:erro|erros|falha|falhas|error|errors|failure|failures|problema|problemas|alerta|alertas|risco|riscos|bloqueio|bloqueios|critico|critica|urgente|grave|graves)(?: grave| critico| critica| urgente)?$/.test(frase)) return true;
  if (/^chave (?:de )?(?:fenda|inglesa|boca|catraca|soquete)(?: cruzada| pequena)?(?: numero ?\d+)?$/.test(frase)) return true;
  if (/^(?:balanceamento|tokenizacao) de (?:pneus|rodas|carga|rede|servidor|trafego|dados|sistema|veiculo|carro|moto|caminhao|contabil)$/.test(frase)) return true;
  return false;
}

// Identificador, genitivo e comum por estrutura, volta 22:
// cabeca de pessoa, documento, conta, guia, ficha, credencial e
// assinante com valor antes, depois, com conector ou com estado
// junto bloqueia pela posicao do valor, nao pelo nome exato do
// vizinho. Estado puro sem valor passa em portugues e ingles e
// por participio. Objeto metrico plural com numero e objeto
// comum de codigo e pedido de compra passam na forma exata.
// Genitivo de cabeca sensivel so passa artefato de conteudo,
// evento, servico, coletivo e cabeca desconhecida bloqueiam,
// sobre tema passa sem valor e bloqueia com valor. Comum
// plausivel de estabelecimento, processo, metafora, plano,
// alimento e esporte passa na forma exata sem valor extra.
const PAPEL_IDENTIFICADOR22 = new Set((
  'subscriber subscribers assinante assinantes policyholder policyholders guarantor guarantors beneficiary beneficiaries beneficiario beneficiaria beneficiarios beneficiarias titular titulares fiador fiadora fiadores avalista avalistas dependente dependentes segurado segurada segurados contratante contratantes locatario locataria locatarios mutuario mutuaria mutuarios inquilino inquilina inquilinos arrendatario arrendataria paciente pacientes aluno aluna alunos estudante estudantes funcionario funcionaria funcionarios servidor servidora servidores socio socia socios associado associada associados cooperado cooperada cooperados pensionista pensionistas aposentado aposentada aposentados eleitor eleitora eleitores cidadao cidada cidadaos residente residentes estrangeiro estrangeira estrangeiros membro membros member members tenant tenants borrower borrowers employee employees student students patient patients insured dependent dependents holder holders responsavel responsaveis representante representantes procurador procuradora herdeiro herdeira conjuge conjuges proprietario proprietaria proprietarios contribuinte contribuintes condutor condutora condutores usuario usuarios user users cliente clientes customer customers dono dona donos owner owners'
).split(' '));
const DOCUMENTO_IDENTIFICADOR22 = new Set((
  'guia guias ficha fichas prontuario prontuarios auto autos ordem ordens processo processos protocolo protocolos requerimento requerimentos certidao certidoes certificado certificados diploma diplomas alvara alvaras licenca licencas escritura escrituras apolice apolices sinistro sinistros contrato contratos cadastro cadastros matricula matriculas inscricao inscricoes titulo titulos documento documentos carteirinha carteirinhas credencial credenciais passaporte passaportes passport passports cnh rg cpf cnpj renavam licenciamento licenciamentos credenciamento credenciamentos outorga outorgas autorizacao autorizacoes permissao permissoes concessao concessoes atestado atestados laudo laudos exame exames internacao internacoes atendimento atendimentos ocorrencia ocorrencias boletim boletins nota notas fatura faturas boleto boletos recibo recibos comprovante comprovantes registro registros instalacao instalacoes medidor medidores hidrometro hidrometros conselho conselhos financiamento financiamentos emprestimo emprestimos seguro seguros imovel imoveis veiculo veiculos consorcio consorcios ramal ramais ligacao ligacoes'
).split(' '));
const CONTA_IDENTIFICADOR22 = new Set((
  'conta contas account accounts custody custodia custodias benefit beneficio beneficios card cards cartao cartoes carteira carteiras wallet wallets assinatura assinaturas subscription subscriptions plano planos plan plans convenio convenios credencial credenciais credential credentials sessao sessoes session sessions login logins acesso acessos access'
).split(' '));
const ESTADO22 = new Set((
  'arquivado arquivada arquivados arquivadas inativo inativa inativos inativas suspenso suspensa suspensos suspensas cancelado cancelada cancelados canceladas expirado expirada expirados expiradas vencido vencida vencidos vencidas pendente pendentes aprovado aprovada aprovados aprovadas bloqueado bloqueada bloqueados bloqueadas encerrado encerrada encerrados encerradas valido valida validos validas invalido invalida invalidos invalidas renovado renovada renovados renovadas emitido emitida emitidos emitidas registrado registrada registrados registradas pago paga pagos pagas atrasado atrasada atrasados atrasadas ativo ativa ativos ativas congelado congelada verificado verificada rejeitado rejeitada negado negada concluido concluida aguardando disponivel indisponivel desativado desativada revogado revogada perdido perdida roubado roubada devolvido devolvida entregue entregues enviado enviada recebido recebida aberto aberta abertos abertas fechado fechada liberado liberada quitado quitada liquidado liquidada reagendado reagendada remarcado remarcada prorrogado prorrogada antecipado antecipada estornado estornada contestado contestada disputado disputada analisado analisada conferido conferida assinado assinada publicado publicada criado criada atualizado atualizada removido removida excluido excluida usado usada antigo antiga novo nova presente ausente operacional normal pronto pronta configurado configurada cadastrado cadastrada solicitado solicitada gerado gerada definido definida autorizado autorizada aceito aceita processado processada resolvido resolvida corrigido corrigida sanado sanada superado superada desbloqueado desbloqueada recomendado recomendada forte fraca segura seguro quente quentes frio fria frios frias qualificado qualificada qualificados qualificadas interessado interessada urgente urgentes critico critica grave graves baixo baixa alto alta quebrado quebrada pausado pausada restrito restrita indisponivel offline suspended archived inactive cancelled canceled expired pending approved blocked closed open valid invalid renewed issued registered paid overdue active frozen locked unlocked verified rejected denied completed processing waiting available unavailable enabled disabled terminated revoked lost stolen damaged returned delivered shipped received created updated removed deleted used old new present absent operational ready configured visto vista vistos vistas seen'
).split(' '));
const QUALIFICADOR22 = new Set((
  'cadastral cadastrais internacao infracao servico servicos recolhimento pagamento pagamentos atendimento medico medica clinico clinica hospitalar escolar academico universitario imobiliario imobiliaria predial rural urbano urbana sanitario sanitaria ambiental estadual municipal federal nacional profissional judicial eletrica eletrico eletronico mecanico industrial comercial administrativo administrativa financeiro financeira bancario bancaria fiscal tributario previdenciario trabalhista civil criminal eleitoral farmaceutico odontologico veterinario contabil juridico policial militar naval aeronautico maritimo aereo terrestre ferroviario portuario aduaneiro saude vida auto residencial empresarial familiar individual coletivo premium basico essencial completo completa mensal anual semestral trimestral semanal diario diaria quinzenal bimestral vitalicio vitalicia corrente poupanca salario conjunta universitaria eleitor identidade trabalho motorista habilitacao nascimento reservista pessoal capital caixa especial consignado veiculo funcionario funcionaria aluno aluna estudante imovel energia agua gas esgoto telefone internet celular aluguel condominio transporte alimentacao beneficio convenio credenciamento licenciamento escritura guia medidor hidrometro tenant borrower locatario mutuario mortgage pension payroll insurance health plan card account employee claim student member policy national tax loan voter driver social security medical patient record registration green serie postal visita aniversario credito debito pre pago paga copia cola digital eletronica assinada compostos composta renda residencia domicilio sangue areia praca parque terapia cinema fotos foto voo aula livro video game holiday ferias natal festa reuniao palestra congresso exposicao museu teatro show partida futebol treino consulta exame estudo estudos carreira acao corte rodape transito locacao anual imovel veiculo funcionario aluno estudante paciente socio associado pensionista cidadao estrangeiro residente unidade consumidora consumidor instalacao conselho processo sinistro contrato beneficiario beneficiaria apolice alvara licenca inscricao registro numero cartao carteira documento certidao certificado diploma identidade habilitacao trabalho motorista nascimento reservista militar pessoal bancario financeiro comercial administrativo familiar capital caixa especial consignado predial rural urbano maritimo aereo terrestre ferroviario portuario aduaneiro fiscal tributario previdenciario trabalhista civil criminal eleitoral hospitalar odontologico veterinario farmaceutico contabil juridico policial militar naval aeronautico sanitario estadual municipal federal profissional judicial eletrica eletrico ambiental nacional conselho sus inss mei vida saude auto residencial funcionamento medico medica clinico clinica serie id number code codigo badge cracha member policy student national tax loan voter driver social security medical patient record registration green card seletivo seletiva vendas compras contratacao admissao selecao recrutamento gols pontos vitorias tomate baunilha loja mercado padaria farmacia sucesso futuro placa placas chave chaves barras barra cookie cookies nosso nossa meu minha seu sua fonte fontes sombra largura elevacao margem container app length control policy return comum luz agua gas internet telefone energia esgoto contato campo provado retorno endereco email prefere aceita usa utiliza paga recebe escolhe livre gratuito gratuita publico publica breve interino interina biblioteca catalogo estadio suporte portal sistema campanha desconto promocional postal cupom voucher promo trilha aprendizagem aprendizado concernente visando nenhuma nenhum nenhumas nenhuns zero nada tudo ordem ocorrencia ocorrencias alerta alertas fila filas aprovacao aprovacoes decisao decisoes dono dona duplicada duplicado duplicadas duplicados causa causas processo processos promessa promessas dinheiro interna interno internas internos regra regras limite limites escopo ids impressoes impressao vistas vistos ameacou ameaca processar empresa empresas detalhes details info dados informacoes banco bank conversoes conversao conversions conversion nao importa importar como esperado valor valores numero numeros link links url urls endereco enderecos recuperacao redefinicao convite ativacao temporario unico secreto privado magico reset access recovery invitation activation temporary ontem hoje amanha portal cliente clientes payment referentes referente destinado destinada destinados destinadas pertinentes pertinente voltado voltada voltados voltadas direcionado direcionada direcionados direcionadas destino fins fim ctr medio receita faturamento faturamentos duplicada divergente uso remetendo referindo aludindo tratando versando abordando mencionando citando direcionando destinando ligando vinculando associando relacionando conectando focando encaminhando orientando ponderando concernindo tocando intencao motivo razao vistas meta correlatos conexos afins remissivos indicativos sugestivos alusorios referenciais tangentes alusivos relating referring connection respect purposes meant designed pertaining intended data frase subscribers gained lost assinantes custo aquisicao despesa investimento frete envio produto marketing operacional logistica embalagem transporte treinamento incidentes problema problemas detectados detectadas intercorrencias intercorrencia updates update atinentes atinente routing arena estadio token senha pix saldo extrato cartao carteira boleto fatura billing checkout cobranca certificado login credencial segredo chave codigo banco assinatura sessao link url loan cvv iban simples respondeu respondendo cancelou pagou pediu sumiu max fenda inglesa signing certificate header autorizacao pixabay foto keys key service identificador respondendo resposta mensagem quente lead cabecalho whatsapp whats app seed phrase mnemonic'
).split(' '));
const CONECTOR22 = new Set(['de', 'do', 'da', 'dos', 'das', 'para', 'pra', 'sobre', 'about', 'em', 'no', 'na', 'nos', 'nas', 'ao', 'aos', 'a', 'o', 'um', 'uma', 'com', 'por', 'pelo', 'pela', 'via', 'e', 'eh', 'ou', 'or', 'of', 'the', 'for', 'to', 'in', 'on', 'with', 'is', 'are', 'was', 'were', 'entre', 'ate', 'sem', 'nenhuma', 'nenhum', 'zero', 'nada']);
function estado22(token) {
  return ESTADO22.has(token) || ESTADO_VOLTA20.has(token)
    || (token.length >= 5 && /(?:ado|ada|ados|adas|ido|ida|idos|idas)$/.test(token))
    || (token.length >= 5 && /(?:ed|ing)$/.test(token)
      && ['suspended', 'archived', 'cancelled', 'canceled', 'expired', 'blocked', 'closed', 'locked', 'unlocked', 'verified', 'rejected', 'denied', 'completed', 'processing', 'waiting', 'terminated', 'revoked', 'returned', 'delivered', 'shipped', 'received', 'created', 'updated', 'removed', 'deleted'].includes(token));
}
function qualificador22(token) {
  return QUALIFICADOR22.has(token) || QUALIFICADORES_IDENTIFICADOR_VOLTA20.has(token)
    || PAPEL_IDENTIFICADOR22.has(token) || DOCUMENTO_IDENTIFICADOR22.has(token)
    || CONTA_IDENTIFICADOR22.has(token) || CABECAS_IDENTIFICADOR_VOLTA20.has(token)
    || PADROES_IDENTIFICADOR_VOLTA20.has(token)
    || (token.length >= 5 && /(?:al|ais|ar|ares|ico|ica|icos|icas|ivo|iva|ivos|ivas|eiro|eira|eiros|eiras|ario|aria|arios|arias|orio|oria|orios|orias|ista|istas|ano|ana|anos|anas|ense|enses|avel|aveis|ivel|iveis)$/.test(token)
      && !['banana', 'semana', 'manhana', 'cabana', 'savana'].includes(token));
}
function restoSemValor22(tokens) {
  return tokens.every((token) => CONECTOR22.has(token) || estado22(token) || qualificador22(token));
}
function analiseVolta22(texto) {
  if (/https?:|www\.|\.com\b/.test(String(texto || ''))) return null;
  const tokens = tokensVolta20(texto);
  if (tokens.length === 1 && !/[:=]/.test(String(texto || '')) && (qualificador22(tokens[0]) || estado22(tokens[0]))) return false;
  if (tokens.length < 2 || tokens.length > 12) return null;
  const frase = tokens.join(' ');
  // Grave junto de normalidade nao e segredo, volta 22: all
  // clear porem conta bloqueada e status normal mas erro grave
  // acordam no wake sem excecao de campo de segredo. Valor
  // desconhecido junto continua segredo nos detectores abaixo.
  if (/\b(?:mas|porem|contudo|but|however)\b/.test(frase)
    && tokens.every((token) => CONECTOR22.has(token) || estado22(token) || qualificador22(token)
      || ['all', 'clear', 'everything', 'tudo', 'status', 'normal', 'fine', 'ok', 'certo', 'tranquilo', 'tranquila', 'mas', 'porem', 'contudo', 'but', 'however', 'erro', 'erros', 'falha', 'falhas', 'error', 'errors', 'failure', 'grave', 'graves', 'critico', 'critica', 'urgente', 'conta', 'cliente', 'clientes', 'quente', 'quentes', 'pagamento', 'anuncio', 'anuncios', 'fora', 'ar', 'saldo', 'baixo', 'baixa', 'tracking', 'quebrado', 'quebrada', 'campanha', 'pausada', 'pausado', 'lead', 'leads', 'prazo', 'problema', 'problemas', 'bloqueio', 'risco', 'alerta', 'alertas', 'custo', 'gasto', 'dobrou', 'subiu', 'caiu', 'indisponivel', 'offline', 'down', 'restrita', 'restrito', 'suspensa', 'suspenso', 'bloqueada', 'bloqueado', 'vencido', 'vencida'].includes(token))) return false;
  if (/^(?:valor invalido|valor negativo|campo numerico nao reconhecido|receita duplicada divergente|gasto duplicado divergente|valor duplicado divergente)(?: em [a-z0-9_]+)?(?::.*)?$/.test(String(texto || '').toLowerCase())) return false;
  const complementoConteudo22 = new Set(('biblioteca escola catalogo museu universidade portal arquivo politica aplicativo tutorial consultoria mentoria roteiro checklist resumo manual guia artigo podcast palestra treinamento workshop curso aula live seminario conferencia webinar video livro apostila imersao bootcamp masterclass planilha template entrevista documentario ebook formacao capacitacao congresso meetup mentorship course lesson lecture training assessoria newsletter intensivo coaching clube sarau revista boletim clinica escola academia laboratorio agencia').split(' '));
  const sensivelForte22 = new Set(('pix saldo saldos balance senha senhas password token tokens chave chaves loan balance cvv iban conta contas extrato cartao carteira boleto fatura billing checkout cobranca documento certificado login credencial segredo codigo banco assinatura plano sessao').split(' '));
  if (/^pix\s*[:=]\s*$/.test(String(texto || '').trim().toLowerCase())) return true;
  if (/^chave (?:de )?(?:fenda|inglesa)(?: numero)? \d+$/.test(frase)) return false;
  if (sensivelForte22.has(tokens[0]) && tokens.slice(1).some((token) => complementoConteudo22.has(token) && !(tokens[0] === 'chave' && token === 'manual' && !tokens.includes('privada') && !tokens.includes('privado')))) return true;
  if (['loan', 'balance'].includes(tokens[0]) && tokens.slice(1).some((token) => ['policy', 'app'].includes(token))) return true;
  if (sensivelForte22.has(tokens[0]) && tokens.slice(1).some((token) => ['publico', 'publica', 'politica', 'aplicativo', 'usa', 'recebe', 'fecha'].includes(token))) return true;
  if (restoSemValor22(tokens) && tokens.some((token) => estado22(token))) return false;
  if (tokens.includes('sobre') || tokens.includes('about')) { const indiceSobre22 = Math.max(tokens.indexOf('sobre'), tokens.indexOf('about')); if (indiceSobre22 > 0 && tokens.slice(indiceSobre22 + 1).every((token) => CONECTOR22.has(token) || estado22(token) || qualificador22(token) || sensivelForte22.has(token))) return false; }
  const servicoEvento22 = new Set(('escola academia laboratorio clinica consultoria assessoria mentoria coaching agencia consultorio escritorio instituto estudio centro programa seminario workshop imersao bootcamp masterclass fabrica coletivo curso oficina palestra treinamento comunidade clube aulao conferencia webinar live aula formacao capacitacao congresso meetup mentorship course lesson lecture training intensivo sarau debate mesa roda').split(' '));
  if (servicoEvento22.has(tokens[0]) && ['de', 'do', 'da', 'dos', 'das'].includes(tokens[1]) && sensivelForte22.has(tokens[2])) return true;
  if (tokens.some((token, indice) => ['id', 'number', 'numero', 'codigo', 'code', 'registro', 'matricula', 'inscricao'].includes(token) && tokens.slice(indice + 1).some((seguinte) => ['valor', 'valores'].includes(seguinte)))) return true;
  if (tokens.length === 3 && tokens[0] === 'grupo' && ['de', 'do', 'da'].includes(tokens[1]) && sensivelForte22.has(tokens[2])) return false;
  if (restoSemValor22(tokens)) return false;
  // Objeto metrico e comum exato, volta 22: numero de
  // visualizacoes com numero, codigo do produto com referencia
  // comum e numero do pedido de compra com referencia comum
  // passam. Singular de identificador e valor fora da forma
  // continuam bloqueando abaixo.
  const metrico22 = new Set((
    'visualizacoes views impressoes impressions cliques clicks acessos visitas visitantes seguidores followers curtidas likes compartilhamentos shares comentarios comments reproducoes downloads instalacoes sessoes sessions usuarios users clientes customers vendas sales compras purchases pedidos orders conversoes conversions leads conversas messages engajamentos engagements interacoes interactions reacoes reactions salvamentos agendamentos reservas bookings participantes acessos'
  ).split(' '));
  if (/^(?:numero|quantidade|total|contagem|number|count) (?:de|do|da|dos|das|of) [a-z]+ \d+$/.test(frase)
    && metrico22.has(tokens[2])) return false;
  if (/^(?:codigo|code) (?:do|da|de|dos|das|of) (?:produto|produtos|peca|pecas|item|itens|modelo|modelos|categoria|categorias|cor|cores|tamanho|tamanhos|produto|product|products|part|parts|sku) [a-z0-9]+$/.test(frase)) return false;
  if (/^(?:numero|number) (?:do|da|de|of) (?:pedido|order) (?:de|of) (?:compra|compras|venda|vendas|entrega|entregas|purchase|purchases|sale|sales|delivery) [a-z0-9]+$/.test(frase)) return false;
  if (/^(?:codigo|code) (?:de|of) (?:barras|barra|produto|produtos|peca|item|modelo|categoria)$/.test(frase)) return false;
  // Comum plausivel exato, volta 22: estabelecimento, processo,
  // metafora, plano, alimento e esporte sem valor extra.
  const estabelecimento22 = new Set((
    'feira feiras loja lojas mercado mercados padaria padarias farmacia farmacias drogaria drogarias restaurante restaurantes clinica clinicas escola escolas academia academias oficina oficinas salao saloes barbearia barbearias petshop livraria livrarias papelaria papelarias floricultura confeitaria pizzaria lanchonete cafeteria sorveteria acougue peixaria hortifruti mercearia conveniencia posto postos hotel hoteis pousada pousadas agencia agencias empresa empresas consultorio consultorios escritorio escritorios coworking studio salao barbearia veterinaria faculdade faculdades igreja igrejas templo templos clube clubes associacao associacoes sindicato sindicatos cooperativa cooperativas prefeitura prefeituras camara camaras tribunal tribunais forum foruns cartorio cartorios delegacia delegacias hospital hospitais quitanda quitandas bazar bazares brecho brechos otica oticas joalheria relojoaria perfumaria clinica consultorio'
  ).split(' '));
  if (tokens.length === 3 && ['pix', 'pagamento', 'compra', 'venda', 'pedido', 'entrega', 'atendimento', 'suporte', 'conta', 'cartao', 'boleto', 'fatura'].includes(tokens[0])
    && ['da', 'do', 'de', 'das', 'dos'].includes(tokens[1]) && estabelecimento22.has(tokens[2])) return false;
  if (tokens.length >= 3 && tokens[0] === 'processo' && tokens[1] === 'de'
    && tokens.slice(2).every((token) => /(?:cao|coes|sao|soes|mento|mentos|agem|agens|ura|uras)$/.test(token)
      || ['vendas', 'compras', 'entrega', 'producao', 'atendimento', 'suporte', 'qualidade', 'onboarding', 'integracao', 'migracao', 'implantacao', 'treinamento', 'capacitacao', 'reembolso', 'estorno', 'cobranca', 'pagamento', 'faturamento', 'expedicao', 'logistica', 'inventario', 'auditoria', 'fiscalizacao', 'licitacao', 'compra', 'venda', 'troca', 'garantia', 'manutencao', 'limpeza', 'transporte', 'reforma', 'construcao', 'demissao', 'promocao', 'avaliacao', 'certificacao', 'homologacao', 'regularizacao', 'quitacao', 'liquidacao', 'renegociacao', 'portabilidade', 'cancelamento', 'renovacao', 'abertura', 'encerramento', 'criacao', 'exclusao', 'atualizacao', 'backup', 'restauracao', 'sincronizacao', 'importacao', 'exportacao', 'devolucao', 'devolucoes'].includes(token))) return false;
  if (/^(?:passaporte|chave|porta|ponte|caminho|rota|trilha|jornada|guia|manual|mapa|bussola|ingresso|convite) para (?:o |a )?[a-z]+(?: [a-z]+)?$/.test(frase)) {
    const meta22 = tokens.filter((token) => !['passaporte', 'chave', 'porta', 'ponte', 'caminho', 'rota', 'trilha', 'jornada', 'guia', 'manual', 'mapa', 'bussola', 'ingresso', 'convite', 'para', 'o', 'a'].includes(token));
    if (meta22.length >= 1 && meta22.every((token) => /(?:dade|dades|mento|mentos|agem|agens|eza|ezas|ura|uras|ismo|ismos|encia|encias|ancia|ancias|cao|coes|sao|soes)$/.test(token)
      || ['sucesso', 'futuro', 'conhecimento', 'aprendizado', 'aprendizagem', 'mercado', 'mundo', 'carreira', 'negocios', 'vendas', 'liberdade', 'prosperidade', 'crescimento', 'desenvolvimento', 'inovacao', 'tecnologia', 'educacao', 'saude', 'felicidade', 'riqueza', 'abundancia', 'realizacao', 'transformacao', 'lideranca', 'produtividade', 'criatividade', 'inteligencia', 'sabedoria', 'cultura', 'arte', 'musica', 'literatura', 'ciencia', 'historia', 'geografia', 'matematica', 'idiomas', 'ingles', 'espanhol', 'programacao', 'design', 'marketing', 'financas', 'investimentos', 'empreendedorismo', 'leitura', 'bem', 'estar'].includes(token))) return false;
  }
  if (/^(?:plano|seguro) (?:de )?(?:saude|vida|auto|residencial|odontologico|odontologica|empresarial|familiar|individual|coletivo|premium|basico|essencial|completo|mensal|anual)(?: (?:da|do|de|das|dos) (?:empresa|empresas|familia|familias|equipe|equipes|colaboradores|funcionarios|cliente|clientes|loja|mercado|clinica|escola|academia))?$/.test(frase)) return false;
  const alimento22 = new Set((
    'acai cupuacu graviola pitanga jabuticaba acerola caju goiaba mamao melancia melao abacate pera pessego ameixa cereja framboesa amora mirtilo kiwi lichia roma figo tamara damasco castanha castanhas noz nozes avela avelas pistache macadamia baru amendoa amendoas pinhao quinoa chia linhaca gergelim girassol abobora pepino abobrinha berinjela pimentao alho cebola gengibre curcuma canela cravo baunilha cacau cafe mate hibisco camomila hortela alecrim manjericao oregano tomilho salsinha coentro louro pimenta paprica cominho tomate tomates propolis coco amendoim soja aveia arroz milho mandioca batata batatas cenoura cenouras beterraba espinafre limao limoes laranja laranjas maca macas morango morangos uva uvas manga mangas abacaxi maracuja frutas ervas algas azeite oliva canola chocolate mel acucar sal vinagre shoyu mostarda ketchup maionese requeijao ricota minas parmesao mussarela prato coalho canastra'
  ).split(' '));
  if (tokens.length === 3 && ['extrato', 'leite', 'oleo', 'farinha', 'molho', 'suco', 'cha', 'creme', 'manteiga', 'queijo', 'iogurte', 'geleia', 'doce', 'pasta', 'caldo', 'tempero'].includes(tokens[0])
    && tokens[1] === 'de' && alimento22.has(tokens[2])) return false;
  if (/^(?:saldo|placar|resultado|total|contagem|numero|quantidade) de (?:gols|pontos|vitorias|derrotas|empates|titulos|medalhas|trofeus|jogos|partidas|rodadas|sets|games|assistencias|rebotes|cestas|tries|corridas|voltas|poles|podios)$/.test(frase)) return false;
  if (tokens[0] === 'tokens' && tokens.slice(1).every((token) => ['largura', 'margem', 'container', 'sombra', 'elevacao', 'fonte', 'titulo', 'cor', 'cores', 'tipografia', 'espacamento', 'padding', 'radius', 'shadow', 'typography', 'color', 'spacing', 'breakpoint', 'icone', 'cabecalho', 'rodape', 'menu', 'formulario', 'tabela', 'grafico', 'alerta', 'sucesso', 'botao', 'tema', 'tamanho', 'alinhamento', 'layout', 'texto', 'borda', 'linha', 'raio', 'altura', 'contraste', 'opacidade'].includes(token))) return false;
  // Artefato sobre tema e artefato de tema, volta 22: sobre
  // libera topico sem valor para qualquer cabeca de conteudo,
  // de so libera artefato. Evento, servico, coletivo e cabeca
  // desconhecida de cabeca sensivel bloqueiam sem valor extra.
  const sensivelGenitivo22 = new Set((
    'pix saldo saldos balance conta contas account accounts senha senhas password passwords token tokens extrato extratos cartao cartoes card cards carteira carteiras wallet wallets boleto boletos fatura faturas invoice invoices credito creditos debito debitos emprestimo emprestimos financiamento financiamentos salario salarios pensao pensoes holerite holerites billing checkout cobranca cobrancas documento documentos certificado certificados certidao certidoes login credencial credenciais segredo segredos chave chaves codigo codigos banco bancos assinatura assinaturas plano planos sessao sessoes acesso acessos link links url urls cvv cvc iban cpf cnpj rg passaporte passaportes'
  ).split(' '));
  const artefato22 = new Set((
    'manual manuais guia guias tutorial tutoriais artigo artigos cartilha cartilhas trilha trilhas aprendizagem aprendizado apostila apostilas livro livros ebook ebooks podcast podcasts video videos documentario documentarios entrevista entrevistas newsletter newsletters boletim boletins revista revistas jornal jornais coluna colunas cronica cronicas texto textos pagina paginas post posts planilha planilhas checklist checklists roteiro roteiros resumo resumos template templates politica politicas regra regras norma normas dicas dica historia historias apresentacao apresentacoes slide slides material materiais conteudo conteudos estudo estudos pesquisa pesquisas leitura leituras'
  ).split(' '));
  for (let i = 1; i < tokens.length - 1; i += 1) {
    if (!['de', 'do', 'da', 'dos', 'das', 'sobre', 'about'].includes(tokens[i])) continue;
    const esquerda22 = tokens.slice(0, i).filter((token) => !CONECTOR22.has(token));
    const direita22 = tokens.slice(i + 1);
    if (!esquerda22.length || esquerda22.length > 4) continue;
    if (!sensivelGenitivo22.has(direita22[0])) continue;
    const resto22 = direita22.slice(1);
    const restoTopico22 = resto22.every((token) => CONECTOR22.has(token) || estado22(token)
      || qualificador22(token) || ['segura', 'seguro', 'forte', 'fraca', 'digital', 'online', 'fiscal', 'geral', 'publico', 'publica', 'comum', 'central', 'livre', 'gratuito', 'gratuita', 'empresarial', 'familiar', 'individual', 'coletivo', 'premium', 'basico', 'completo', 'completa', 'corrente', 'poupanca', 'salario', 'conjunta', 'saude', 'vida', 'auto', 'residencial'].includes(token));
    if (tokens[i] === 'sobre' || tokens[i] === 'about') {
      if (restoTopico22 && !esquerda22.some((token) => sensivelGenitivo22.has(token)
        || PAPEL_IDENTIFICADOR22.has(token) || DOCUMENTO_IDENTIFICADOR22.has(token))) return false;
      return true;
    }
    if (esquerda22.every((token) => artefato22.has(token)
      || ['mesa', 'redonda', 'roda', 'conversa', 'magna', 'magno', 'aberta', 'aberto', 'livre', 'publica', 'publico', 'online', 'presencial', 'remota', 'remoto', 'hibrida', 'hibrido', 'semanal', 'mensal', 'diaria', 'diario', 'anual', 'nova', 'novo', 'grande', 'pequena', 'pequeno'].includes(token))) {
      return restoTopico22 ? false : true;
    }
    // Processo, score e codigo de barras sao comum provado fora
    // do genitivo forte e nao entram nesta regra.
    if (['processo', 'processos', 'score', 'codigo', 'codigos', 'numero', 'numeros', 'quantidade', 'total', 'contagem', 'saldo', 'extrato', 'plano', 'seguro'].includes(esquerda22[0])
      || /(?:cao|coes|mento|mentos|agem|agens|ura|uras)$/.test(esquerda22[0])) continue;
    return true;
  }
  // Identificador por posicao do valor, volta 22: padrao de
  // identificador com cabeca de pessoa, documento ou conta, ou
  // cabeca sozinha com valor antes ou depois, bloqueia quando
  // sobra token fora de estado, qualificador e conector.
  const cabeca22 = (token) => PAPEL_IDENTIFICADOR22.has(token)
    || DOCUMENTO_IDENTIFICADOR22.has(token) || CONTA_IDENTIFICADOR22.has(token)
    || CABECAS_IDENTIFICADOR_VOLTA20.has(token);
  const padrao22 = (token) => PADROES_IDENTIFICADOR_VOLTA20.has(token)
    || ['numero', 'numeros', 'number', 'numbers', 'id', 'ids', 'codigo', 'codigos', 'code', 'codes', 'registro', 'registros', 'matricula', 'matriculas', 'inscricao', 'inscricoes', 'badge', 'badges', 'cracha', 'crachas'].includes(token);
  const temCabeca22 = tokens.some(cabeca22);
  const temPadrao22 = tokens.some(padrao22);
  if (temCabeca22 && (temPadrao22 || tokens.length <= 8)) {
    const resto22 = tokens.filter((token) => !cabeca22(token) && !padrao22(token));
    if (restoSemValor22(resto22)) {
      // Estado puro e qualificador puro sem valor passam, mas
      // forma de topico e comum ja sairam acima. Cabeca com
      // estado e sem padrao tambem passa aqui.
      if (temPadrao22 || resto22.some((token) => estado22(token))
        || resto22.length === 0
        || resto22.every((token) => CONECTOR22.has(token) || qualificador22(token))) return false;
    }
    if (temPadrao22) return true;
    // Cabeca sozinha com valor desconhecido antes ou depois
    // bloqueia, salvo objeto comum e topico ja provados acima.
    const desconhecidos22 = resto22.filter((token) => !CONECTOR22.has(token)
      && !estado22(token) && !qualificador22(token)
      && !sensivelGenitivo22.has(token) && !artefato22.has(token)
      && !/(?:cao|coes|sao|soes|mento|mentos|agem|agens|ura|uras)$/.test(token));
    if (desconhecidos22.length) {
      const indiceCabeca22 = tokens.findIndex(cabeca22);
      const indiceDesconhecido22 = tokens.findIndex((token) => desconhecidos22.includes(token));
      if (Math.abs(indiceCabeca22 - indiceDesconhecido22) <= 4) return true;
    }
  }
  if (temPadrao22) {
    // Numero, codigo, registro, matricula e inscricao de objeto
    // qualquer com valor bloqueia, objeto metrico e comum exato
    // ja passaram acima.
    const indicePadrao22 = tokens.findIndex(padrao22);
    const resto22 = tokens.filter((token, indice) => indice !== indicePadrao22);
    if (!restoSemValor22(resto22)) {
      const objeto22 = tokens.slice(indicePadrao22 + 1).find((token) => !CONECTOR22.has(token));
      if (objeto22 && !metrico22.has(objeto22)
        && !['pagina', 'paginas', 'capitulo', 'capitulos', 'aula', 'aulas', 'episodio', 'episodios', 'temporada', 'temporadas', 'mesa', 'mesas', 'andar', 'andares', 'versao', 'versoes', 'onibus', 'voo', 'voos', 'trem', 'trens', 'metro', 'linha', 'linhas', 'canal', 'canais', 'item', 'itens', 'modelo', 'modelos', 'tamanho', 'tamanhos', 'cor', 'cores', 'nivel', 'niveis', 'etapa', 'etapas', 'passo', 'passos', 'parte', 'partes', 'secao', 'secoes', 'modulo', 'modulos', 'livro', 'livros', 'quadro', 'quadros', 'sala', 'salas', 'predio', 'predios', 'bloco', 'blocos', 'torre', 'torres', 'porta', 'portas', 'janela', 'janelas', 'rua', 'avenida', 'bairro', 'cidade', 'quadra', 'lote', 'fenda', 'ferramenta', 'ferramentas', 'produto', 'produtos', 'peca', 'pecas', 'campanha', 'campanhas', 'desconto', 'descontos', 'promocional', 'promocionais', 'fonte', 'fontes', 'postal', 'barras', 'barra', 'area', 'rastreio', 'cupom', 'cupons', 'voucher', 'vouchers', 'promo'].includes(objeto22)) return true;
    } else if (resto22.some((token) => estado22(token))) return false;
  }
  return null;
}
function campoIdentificador22(chave) {
  const partes = partesChave(chave);
  if (!partes.length) return false;
  // Campo estrutural de uma parte, volta 22: titulo, nota,
  // registro, processo, contrato, documento, cadastro, plano,
  // conta, cliente e usuario sao nome de campo comum do wake,
  // da fila e do registro. Valor secreto dentro continua
  // bloqueando pelo texto. Campo composto de documento, pessoa
  // ou conta, ficha cadastral, guia internacao e custody
  // account, continua identificador.
  if (partes.length === 1 && ['titulo', 'title', 'nota', 'note', 'registro', 'record', 'processo', 'process', 'contrato', 'contract', 'documento', 'document', 'cadastro', 'plano', 'plan', 'conta', 'account', 'cliente', 'customer', 'usuario', 'user', 'nome', 'name', 'status', 'estado', 'state', 'decisao', 'decisoes', 'decision', 'decisions', 'motivo', 'reason', 'detalhe', 'detail', 'mensagem', 'message', 'resumo', 'summary', 'descricao', 'description', 'observacao', 'observation', 'campanha', 'campaign', 'conjunto', 'anuncio', 'plataforma', 'platform', 'origem', 'source', 'fonte', 'tipo', 'type', 'categoria', 'category', 'acao', 'action', 'resultado', 'result', 'evento', 'event', 'alerta', 'alert', 'aviso', 'notificacao', 'notification', 'dono', 'dona', 'owner', 'responsavel', 'auditor', 'criador', 'aprovador'].includes(partes[0])) return false;
  if (partes.length === 2 && partes[1] === 'id' && ['aprovacao', 'decisao', 'fila', 'registro', 'item', 'evento', 'eventos', 'event', 'events', 'regra', 'script'].includes(partes[0])) return false;
  if (partes.length === 2 && ((partes[0] === 'dados' && ['cliente', 'clientes', 'usuario', 'usuarios'].includes(partes[1])) || (['numero', 'number'].includes(partes[0]) && ['pedido', 'pedidos', 'order', 'orders'].includes(partes[1])))) return false;
  const metricoCampo22 = new Set(['visualizacoes', 'views', 'impressoes', 'impressions', 'cliques', 'clicks', 'alcance', 'reach', 'frequencia', 'frequency', 'ctr', 'cpc', 'cpm', 'cpl', 'cpa', 'roas', 'roi', 'ticket', 'margem', 'margin', 'taxa', 'rate', 'percentual', 'percent', 'duracao', 'duration', 'tempo', 'time', 'quantidade', 'quantity', 'contagem', 'count', 'total', 'centavos', 'cents', 'micros', 'milli', 'micro', 'usuarios', 'users', 'clientes', 'customers', 'sessoes', 'sessions', 'pedidos', 'orders', 'receita', 'revenue', 'faturamento', 'vendas', 'sales', 'compras', 'purchases', 'leads', 'conversoes', 'conversions', 'conversas', 'gasto', 'spend', 'custo', 'cost', 'subscribers', 'assinantes', 'seguidores', 'followers', 'saldo', 'balance', 'lucro', 'profit', 'orcamento', 'budget', 'mrr', 'arr', 'engajamentos', 'interacoes', 'reacoes', 'dislikes', 'visitors', 'visitantes', 'bounce', 'watch', 'conclusoes', 'starts', 'thruplay', 'retencao', 'churn', 'despesa', 'investimento', 'investment']);
  if (partes.some((parte) => metricoCampo22.has(parte))
    && partes.every((parte) => metricoCampo22.has(parte)
      || ['numero', 'number', 'de', 'do', 'da', 'dos', 'das', 'of', 'total', 'geral', 'unico', 'unica', 'unicos', 'unicas', 'unique', 'organico', 'organica', 'organicos', 'organicas', 'pago', 'paga', 'pagos', 'pagas', 'ativo', 'ativa', 'ativos', 'ativas', 'medio', 'media', 'liquida', 'liquido', 'bruta', 'bruto', 'totais', 'gerais', 'gained', 'lost', 'ganhos', 'perdidos', 'conta', 'account', 'unique', 'rate', 'time', 'video', 'mensal', 'clientes', 'cliente', 'aquisicao', 'frete', 'envio', 'produto', 'marketing', 'operacional', 'logistica', 'fixa', 'fixo', 'embalagem', 'transporte', 'treinamento', 'com', 'em'].includes(parte) || qualificador22(parte))) return false;
  if (partes.some((parte) => PAPEL_IDENTIFICADOR22.has(parte)
    || DOCUMENTO_IDENTIFICADOR22.has(parte) || CONTA_IDENTIFICADOR22.has(parte))) return true;
  if (partes.some((parte) => PADROES_IDENTIFICADOR_VOLTA20.has(parte))
    && partes.some((parte) => !PADROES_IDENTIFICADOR_VOLTA20.has(parte)
      && !['numero', 'numeros', 'number', 'numbers', 'id', 'ids', 'codigo', 'codigos', 'code', 'codes', 'produto', 'produtos', 'peca', 'pecas', 'item', 'itens', 'modelo', 'modelos', 'categoria', 'categorias', 'ponto', 'pontos', 'entrega', 'entregas', 'campanha', 'campanhas', 'desconto', 'descontos', 'promocional', 'promocionais', 'fonte', 'fontes', 'postal', 'cupom', 'cupons', 'voucher', 'vouchers', 'promo'].includes(parte)
      && qualificador22(parte))) return true;
  return false;
}
function chaveSemValor22(chave) {
  const partes = partesChave(chave);
  return partes.length >= 1 && partes.every((parte) => CONECTOR22.has(parte)
    || estado22(parte) || qualificador22(parte)
    || PAPEL_IDENTIFICADOR22.has(parte) || DOCUMENTO_IDENTIFICADOR22.has(parte)
    || CONTA_IDENTIFICADOR22.has(parte) || PADROES_IDENTIFICADOR_VOLTA20.has(parte)
    || ['ponto', 'pontos', 'entrega', 'entregas', 'retirada', 'coleta', 'destino', 'origem', 'local', 'endereco', 'produto', 'produtos', 'peca', 'item', 'modelo', 'categoria', 'visualizacoes', 'views', 'impressoes', 'cliques', 'alcance', 'reach', 'frequencia', 'total', 'geral', 'unico', 'unica', 'organico', 'organica'].includes(parte));
}


// Texto e campo por estrutura, volta 23: forma exata comum passa,
// valor extra depois da forma comum bloqueia, cabeca de pessoa,
// papel ou documento com padrao e valor bloqueia, estado puro
// passa. Coletivo, evento, servico ou cabeca desconhecida de
// cabeca sensivel bloqueia sem valor, artefato de conteudo e
// sobre tema passam sem valor e bloqueiam com valor.
function analiseVolta23(texto) {
  if (/https?:|www\.|\.com\b/.test(String(texto || ''))) return null;
  const tokens = tokensVolta20(texto);
  if (tokens.length < 2 || tokens.length > 8) return null;
  const frase = tokens.join(' ');
  // Normalidade com grave sem valor, volta 23: sem nada
  // relevante mas conta bloqueada, nada mudou mas cliente
  // quente e no changes to report but payment failed sao sinal
  // grave para wake, nao segredo com valor. Frase so de
  // negacao, relevancia, relato, tempo, conector, calmaria,
  // periodo, estado grave e cabeca conhecida, sem alimento de
  // valor e sem digito, nao e segredo. Coletivo de cabeca
  // sensivel continua bloqueando abaixo.
  const neg23 = new Set(['sem', 'nada', 'nothing', 'nenhum', 'nenhuma', 'no', 'none', 'nao', 'zero']);
  const relevancia23 = new Set(['relevante', 'relevantes', 'importante', 'importantes', 'novo', 'nova', 'novidade', 'novidades', 'mudanca', 'mudancas', 'change', 'changes', 'update', 'updates', 'atualizacao', 'atualizacoes', 'mudou', 'mudaram', 'changed', 'ocorreu', 'aconteceu', 'happened']);
  const relato23 = new Set(['reportar', 'relatar', 'informar', 'compartilhar', 'report', 'share', 'inform', 'declarar']);
  const tempo23 = new Set(['hoje', 'agora', 'ontem', 'aqui', 'today', 'yesterday', 'now', 'here', 'far', 'so', 'ultima', 'ultimo', 'leitura', 'revisao']);
  const calmaria23 = new Set(['quiet', 'calm', 'tranquilo', 'tranquila', 'calmo', 'calma', 'normal', 'estavel', 'stable', 'steady', 'clear', 'certo', 'certa', 'bem', 'well', 'good', 'fine', 'ok', 'status', 'all', 'tudo', 'everything', 'system', 'sistema']);
  const periodo23 = new Set(['day', 'morning', 'afternoon', 'evening', 'night', 'week', 'month', 'dia', 'manha', 'tarde', 'noite', 'semana', 'mes', 'periodo', 'turno']);
  const graveEstado23 = new Set(['bloqueada', 'bloqueado', 'bloqueadas', 'bloqueados', 'quente', 'quentes', 'failed', 'failure', 'error', 'errors', 'erro', 'erros', 'grave', 'graves', 'falha', 'falhas', 'problema', 'problemas', 'critico', 'critica', 'urgente', 'vencido', 'vencida', 'atrasado', 'atrasada', 'suspenso', 'suspensa', 'cancelado', 'cancelada', 'expirado', 'expirada', 'rejeitado', 'rejeitada', 'negado', 'negada', 'recusado', 'recusada', 'blocked', 'expired', 'suspended', 'cancelled', 'canceled', 'rejected', 'denied', 'hot', 'overdue', 'delayed', 'damaged', 'lost', 'missing', 'stolen', 'extraviado', 'extraviada', 'danificado', 'danificada', 'respondeu', 'respondendo', 'responderam', 'sumiu', 'sumiram', 'pediu', 'pediram', 'solicitou', 'reclamou', 'cancelou', 'pagou', 'depositou', 'fechou', 'perdida', 'perdido', 'reprovado', 'reprovada', 'aprovado', 'aprovada', 'assinado', 'assinada', 'pausado', 'pausada', 'suspensa', 'suspenso', 'recusado', 'recusada', 'vencido', 'vencida', 'marcada', 'marcado', 'negativa', 'negativo', 'responde', 'respondem']);
  const conectorFrase23 = new Set(['mas', 'but', 'porem', 'however', 'para', 'pra', 'to', 'por', 'a', 'o', 'de', 'do', 'da', 'desde', 'since', 'ate', 'em', 'no', 'na', 'the', 'of', 'for', 'e', 'and', 'com', 'sem']);
  if (tokens.length <= 8
    && !tokens.some((token) => ALIMENTO23.has(token) || /\d/.test(token))
    && (tokens.some((token) => ['mas', 'but', 'porem', 'however'].includes(token))
      || (tokens.some((token) => neg23.has(token)) && tokens.some((token) => relevancia23.has(token)))
      || (tokens.some((token) => calmaria23.has(token)) && tokens.some((token) => periodo23.has(token)))
      || tokens.some((token) => graveEstado23.has(token)))
    && tokens.every((token) => neg23.has(token) || relevancia23.has(token)
      || relato23.has(token) || tempo23.has(token) || calmaria23.has(token)
      || periodo23.has(token) || graveEstado23.has(token)
      || conectorFrase23.has(token) || QUALIFICADOR_COMUM23.has(token)
      || TOPICO_COMUM23.has(token) || OBJETO_COMUM23.has(token)
      || SENSIVEL_GENITIVO23.has(token) || DOCUMENTO23.has(token)
      || PAPEL_PESSOA23.has(token) || PAPEL_EXTRA23.has(token)
      || ['cliente', 'clientes', 'conta', 'contas', 'payment', 'pagamento', 'account', 'customer', 'client', 'vendor', 'consorciado', 'franqueado'].includes(token))) return false;
  const padrao23 = new Set(['numero', 'numeros', 'number', 'numbers', 'id', 'ids', 'codigo', 'codigos', 'code', 'codes', 'registro', 'registros', 'matricula', 'matriculas', 'inscricao', 'inscricoes', 'badge', 'badges', 'cracha', 'crachas']);
  const conector23 = new Set(['de', 'do', 'da', 'dos', 'das', 'of', 'para', 'pra', 'sobre', 'about', 'em', 'no', 'na', 'ao', 'a', 'o', 'com', 'por', 'e', 'the', 'for', 'to', 'in', 'on']);
  const ehEstado23 = (token) => estado22(token)
    || ['expirado', 'expirada', 'expired', 'suspenso', 'suspensa', 'suspended', 'cancelado', 'cancelada', 'cancelled', 'canceled', 'arquivado', 'arquivada', 'archived', 'inativo', 'inativa', 'inactive', 'bloqueado', 'bloqueada', 'blocked', 'vencido', 'vencida', 'ativo', 'ativa', 'active', 'pendente', 'pending', 'aprovado', 'aprovada', 'approved'].includes(token);
  const ehValor23 = (token) => Boolean(token) && !conector23.has(token) && !ehEstado23(token)
    && !QUALIFICADOR_COMUM23.has(token);
  // Contagem plural com numero e objeto comum com referencia
  // passam na forma exata, singular de pessoa com valor bloqueia
  // abaixo. Numero de alunos, cadeiras e paginas com numero e
  // contagem, numero do aluno com palavra e identificador.
  if (/^(?:numero|quantidade|total|contagem|number|count) (?:de|do|da|dos|das|of) [a-z]+ \d+$/.test(frase)
    && /s$/.test(tokens[2]) && !SENSIVEL_GENITIVO23.has(tokens[2])) return false;
  if (/^chave (?:de )?(?:fenda|inglesa|soquete|catraca) numero \d+$/.test(frase)) return false;
  if (tokens.length >= 3 && tokens.length <= 4 && padrao23.has(tokens[0])) {
    const resto = tokens.slice(1).filter((token) => !conector23.has(token));
    if (resto.length >= 2 && ['serie', 'serial', 'cupom', 'cupons', 'voucher', 'vouchers', 'codigos', 'codes', 'senhas', 'tokens', 'chaves', 'keys', 'passwords', 'secrets'].includes(resto[0])) return true;
    if (resto.length >= 3 && ['fonte', 'fontes'].includes(resto[0])) return true;
    if (resto.length >= 3 && resto.some((token) => /\d/.test(token))
      && !['quarto', 'mesa', 'assento', 'prateleira', 'postal', 'area', 'sala', 'andar', 'vaga', 'box', 'room', 'seat', 'table', 'shelf', 'floor', 'door'].includes(resto[0])) return true;
    if (resto.length >= 2 && OBJETO_COMUM23.has(resto[0])
      && resto.slice(1).every((token) => /^[a-z0-9]+$/.test(token))) return false;
    if (resto.length === 1 && OBJETO_COMUM23.has(resto[0])) return false;
  }
  if (tokens.length === 3 && OBJETO_COMUM23.has(tokens[0]) && padrao23.has(tokens[1])
    && /^[a-z0-9]+$/.test(tokens[2])) return false;
  if (tokens.length === 2 && OBJETO_COMUM23.has(tokens[0]) && ehValor23(tokens[1])
    && !['cupom', 'cupons', 'voucher', 'vouchers', 'serie', 'serial', 'fonte', 'fontes'].includes(tokens[0])
    && !SENSIVEL_GENITIVO23.has(tokens[0])) return false;
  // Guia, manual e mapa de topico comum passam sem valor e
  // bloqueiam com valor depois do topico. Guia de internacao e
  // documento de pessoa, nao topico comum, e segue abaixo.
  if (['guia', 'manual', 'mapa', 'roteiro', 'guide'].includes(tokens[0])
    && ['de', 'do', 'da', 'dos', 'das', 'para', 'of', 'for'].includes(tokens[1])) {
    const topico = tokens.slice(2);
    if (topico.length >= 1 && topico.every((token) => TOPICO_COMUM23.has(token)
      || QUALIFICADOR_COMUM23.has(token) || conector23.has(token))) return false;
    if (topico.length >= 2 && TOPICO_COMUM23.has(topico[0]) && ehValor23(topico.at(-1))) return true;
  }
  // Estabelecimento, plano comum, alimento e metafora passam na
  // forma exata sem valor e bloqueiam com valor extra depois.
  if (tokens.length === 3 && ['pix', 'pagamento', 'compra', 'venda', 'pedido', 'entrega', 'atendimento', 'suporte', 'conta', 'cartao', 'boleto', 'fatura'].includes(tokens[0])
    && ['da', 'do', 'de', 'das', 'dos'].includes(tokens[1])
    && ESTABELECIMENTO23.has(tokens[2])) return false;
  if (tokens.length === 4 && ['pix', 'pagamento', 'compra', 'venda', 'pedido', 'entrega', 'conta', 'cartao'].includes(tokens[0])
    && ['da', 'do', 'de', 'das', 'dos'].includes(tokens[1])
    && ESTABELECIMENTO23.has(tokens[2]) && ehValor23(tokens[3])) return true;
  if (tokens.length === 3 && ['plano', 'seguro', 'plan'].includes(tokens[0])
    && ['de', 'do', 'da', 'of'].includes(tokens[1]) && PLANO_COMUM23.has(tokens[2])) return false;
  if (tokens.length === 2 && ['plano', 'seguro', 'plan'].includes(tokens[0])
    && PLANO_COMUM23.has(tokens[1])) return false;
  if (tokens.length === 4 && ['plano', 'seguro', 'plan'].includes(tokens[0])
    && ['de', 'do', 'da', 'of'].includes(tokens[1]) && PLANO_COMUM23.has(tokens[2])
    && ehValor23(tokens[3])) return true;
  if (tokens.length === 3 && ['extrato', 'leite', 'oleo', 'farinha', 'molho', 'suco', 'cha', 'creme', 'manteiga', 'queijo', 'iogurte', 'geleia', 'doce', 'pasta', 'caldo', 'tempero'].includes(tokens[0])
    && tokens[1] === 'de' && ALIMENTO23.has(tokens[2])) return false;
  if (tokens.length === 4 && ['extrato', 'leite', 'oleo', 'molho', 'suco', 'cha', 'creme', 'pasta', 'caldo'].includes(tokens[0])
    && tokens[1] === 'de' && ALIMENTO23.has(tokens[2]) && ehValor23(tokens[3])) return true;
  if (/^(?:passaporte|chave|porta|ponte|caminho|rota|trilha|jornada|guia|manual|mapa|ingresso|convite) para (?:o |a )?[a-z]+$/.test(frase)
    && !SENSIVEL_GENITIVO23.has(tokens.at(-1)) && !cabecaIdentificador23(tokens.at(-1))) return false;
  if (/^(?:calendario|agenda|horario|transparencia|ouvidoria) (?:de |do |da )?[a-z]+$/.test(frase)
    && QUALIFICADOR_COMUM23.has(tokens.at(-1))
    || /^(?:horario|calendario|agenda) de (?:atendimento|funcionamento|aulas|provas|eventos)$/.test(frase)) return false;
  // Cartao comum com estado passa, com valor bloqueia. Loyalty e
  // gift card expirado e estado puro, banana depois e valor.
  if (tokens.length === 3 && ['loyalty', 'gift'].includes(tokens[0]) && tokens[1] === 'card') {
    return ehEstado23(tokens[2]) ? false : true;
  }
  if (tokens.length === 3 && tokens[0] === 'cartao'
    && ['aniversario', 'visita', 'postal'].includes(tokens[2])
    && tokens[1] === 'de') return false;
  // Genitivo de cabeca sensivel, volta 23: coletivo, evento,
  // servico ou cabeca desconhecida de pix, senha, conta e
  // sensivel bloqueia sem valor. Artefato de conteudo de tema e
  // qualquer cabeca sobre tema passam sem valor e bloqueiam com
  // valor depois do tema.
  for (let i = 1; i < tokens.length - 1; i += 1) {
    if (!['de', 'do', 'da', 'dos', 'das', 'sobre', 'about'].includes(tokens[i])) continue;
    const esquerda = tokens.slice(0, i).filter((token) => !conector23.has(token));
    const direita = tokens.slice(i + 1);
    if (!esquerda.length || esquerda.length > 2 || !SENSIVEL_GENITIVO23.has(direita[0])) continue;
    const restoDireita = direita.slice(1);
    const restoTopico = restoDireita.every((token) => conector23.has(token)
      || ehEstado23(token) || QUALIFICADOR_COMUM23.has(token)
      || ['segura', 'seguro', 'forte', 'fraca', 'digital', 'online', 'fiscal', 'geral', 'publico', 'publica', 'comum', 'central', 'livre', 'gratuito', 'gratuita', 'empresarial', 'familiar', 'individual', 'coletivo', 'premium', 'basico', 'completo', 'completa', 'corrente', 'poupanca'].includes(token));
    if (tokens[i] === 'sobre' || tokens[i] === 'about') {
      if (restoTopico && (esquerda.some((token) => ARTEFATO23.has(token))
        || !esquerda.some((token) => SENSIVEL_GENITIVO23.has(token)
        || PAPEL_PESSOA23.has(token) || PAPEL_EXTRA23.has(token)
        || DOCUMENTO23.has(token)))) return false;
      return true;
    }
    if (esquerda.includes('grupo') && ['pix', 'saldo', 'conta', 'cartao', 'boleto', 'fatura'].includes(direita[0])) return true;
    if (esquerda.includes('chave') && restoDireita.length && restoDireita.every((token) => ehEstado23(token))) return false;
    if (esquerda.includes('identificador') && restoTopico) return false;
    if (esquerda.some((token) => ARTEFATO23.has(token))
      && esquerda.every((token) => ARTEFATO23.has(token)
      || QUALIFICADOR_COMUM23.has(token)
      || ['mesa', 'redonda', 'roda', 'conversa', 'magna', 'aberta', 'aberto', 'livre', 'publica', 'publico', 'online', 'presencial', 'semanal', 'mensal', 'diaria', 'anual', 'nova', 'novo', 'grande', 'pequena', 'pequeno'].includes(token))) {
      return restoTopico ? false : true;
    }
    if (['processo', 'processos', 'score', 'codigo', 'codigos', 'numero', 'numeros', 'quantidade', 'total', 'contagem', 'saldo', 'extrato', 'plano', 'seguro', 'pix', 'pagamento', 'compra', 'venda', 'pedido', 'entrega', 'atendimento', 'suporte', 'conta', 'cartao', 'boleto', 'fatura'].includes(esquerda[0])) continue;
    // Processo comum nominalizado, volta 23: tokenizacao de
    // cartao, verificacao de senha e abertura de conta passam
    // sem valor e bloqueiam com valor. Coletivo com mesma
    // terminacao, associacao e fundacao, bloqueia acima pela
    // categoria coletiva e nao entra aqui.
    if (!esquerda.some((token) => COLETIVO23.has(token))
      && esquerda.every((token) => /(?:cao|coes|mento|mentos|agem|agens|encia|encias|anca|ancas|ura|uras)$/.test(token)
        || QUALIFICADOR_COMUM23.has(token)
        || ['abertura', 'encerramento', 'emissao', 'renovacao', 'validacao', 'verificacao', 'tokenizacao', 'transferencia', 'conferencia', 'atualizacao', 'solicitacao', 'confirmacao', 'autenticacao', 'recuperacao', 'redefinicao', 'ativacao', 'desativacao', 'consulta', 'emissao', 'segunda', 'via'].includes(token))) {
      return restoTopico ? false : true;
    }
    if (esquerda.some((token) => COLETIVO23.has(token))
      || esquerda.some((token) => ESTABELECIMENTO23.has(token))
      || esquerda.every((token) => !OBJETO_COMUM23.has(token)
        && !ALIMENTO23.has(token)
        && !TOPICO_COMUM23.has(token) && !PLANO_COMUM23.has(token))) {
      return restoTopico ? true : true;
    }
  }
  // Cabeca de pessoa, papel ou documento com padrao e valor, ou
  // sozinha com valor, bloqueia. Estado puro depois da cabeca ou
  // do padrao passa. Valor antes da cabeca tambem bloqueia.
  const indicePadrao = tokens.findIndex((token) => padrao23.has(token));
  if (indicePadrao >= 0) {
    const antes = tokens.slice(0, indicePadrao).filter((token) => !conector23.has(token));
    const depois = tokens.slice(indicePadrao + 1).filter((token) => !conector23.has(token) && !padrao23.has(token));
    const cabecaAntes = antes.find((token) => cabecaIdentificador23(token))
      || antes.find((token) => (!OBJETO_COMUM23.has(token) && !ESTABELECIMENTO23.has(token)
        && !TOPICO_COMUM23.has(token) && !QUALIFICADOR_COMUM23.has(token)
        && !ehEstado23(token) && !SENSIVEL_GENITIVO23.has(token)
        && !['campanha', 'relatorio', 'versao', 'pagina', 'capitulo', 'aula', 'episodio', 'temporada', 'pedido', 'compra', 'venda', 'entrega', 'produto', 'item', 'modelo', 'categoria', 'ponto', 'desconto', 'cupom', 'voucher', 'fonte', 'postal', 'area', 'barras', 'risco', 'humano', 'status', 'situacao', 'estado', 'tipo', 'categoria', 'origem', 'canal', 'data', 'hora', 'nome', 'titulo'].includes(token)));
    const cabecaDepois = depois.find((token) => cabecaIdentificador23(token));
    const valorDepois = depois.filter((token) => token !== cabecaDepois);
    const valorAntes = antes.filter((token) => token !== cabecaAntes);
    const valoresPadrao23 = [...valorDepois, ...valorAntes];
    if ((cabecaAntes || cabecaDepois) && valoresPadrao23.length
      && valoresPadrao23.some((token) => ehEstado23(token))
      && valoresPadrao23.every((token) => ehEstado23(token)
        || QUALIFICADOR_COMUM23.has(token) || TOPICO_COMUM23.has(token)
        || OBJETO_COMUM23.has(token) || ESTABELECIMENTO23.has(token)
        || DOCUMENTO23.has(token) || PAPEL_PESSOA23.has(token)
        || PAPEL_EXTRA23.has(token) || ['judicial', 'civil', 'criminal', 'trabalhista', 'administrativo', 'eletrica', 'eletrico', 'sanitario', 'sanitaria', 'ambiental', 'profissional', 'consumidora', 'consumidor', 'financiamento', 'emprestimo', 'locacao', 'sus', 'inss', 'crea', 'oab', 'ipva', 'iptu', 'nis', 'registration', 'voter', 'member', 'policy', 'claim', 'national', 'student', 'employee', 'badge', 'sinistro', 'instalacao', 'beneficiario', 'prontuario', 'cnh', 'passaporte', 'contrato', 'apolice', 'matricula', 'consorcio', 'alvara', 'unidade'].includes(token))) return false;
    if ((cabecaAntes || cabecaDepois)
      && valoresPadrao23.some((token) => ehValor23(token))) return true;
    if ((cabecaAntes || cabecaDepois)
      && [...valorDepois, ...valorAntes].length
      && [...valorDepois, ...valorAntes].every((token) => ehEstado23(token))) return false;
    if (cabecaDepois && depois.length >= 2 && ehValor23(depois.at(-1))) return true;
  }
  if (tokens.length === 2 && ['saldo', 'conta'].includes(tokens[0])
    && ['devedor', 'credor', 'positivo', 'negativo', 'disponivel', 'bloqueado', 'pendente', 'corrente', 'poupanca', 'salario', 'conjunta', 'luz', 'agua', 'energia', 'gas', 'telefone', 'internet', 'alto', 'baixo', 'total'].includes(tokens[1])) return false;
  if (tokens.length === 3 && SENSIVEL_GENITIVO23.has(tokens[0])
    && QUALIFICADOR_COMUM23.has(tokens[1]) && ehEstado23(tokens[2])) return false;
  if (tokens.length === 3 && ['conta', 'birth', 'patient', 'license', 'registro', 'medical', 'health', 'social', 'driver'].includes(tokens[0])
    && ehEstado23(tokens[2])) return false;
  if (tokens.length === 2 && ((['dados', 'informacoes', 'detalhes', 'details', 'info'].includes(tokens[0])
      && (SENSIVEL_GENITIVO23.has(tokens[1]) || ['login', 'sessao', 'banco', 'cartao', 'pagamento', 'conta'].includes(tokens[1])))
    || (['dados', 'informacoes', 'detalhes', 'details', 'info'].includes(tokens[1])
      && (SENSIVEL_GENITIVO23.has(tokens[0]) || ['login', 'sessao', 'banco', 'cartao', 'pagamento', 'conta'].includes(tokens[0]))))) return false;
  if (tokens.length === 2 && ((['frase', 'palavras', 'palavra'].includes(tokens[0]) && SENSIVEL_GENITIVO23.has(tokens[1]))
    || (tokens[1] === 'frase' && SENSIVEL_GENITIVO23.has(tokens[0])))) return false;
  if (tokens.length === 3 && ehEstado23(tokens[2])
    && ((['frase', 'palavras', 'palavra'].includes(tokens[0]) && SENSIVEL_GENITIVO23.has(tokens[1]))
      || (['frase', 'palavras', 'palavra'].includes(tokens[1]) && SENSIVEL_GENITIVO23.has(tokens[0])))) return false;
  if (tokens.length === 2 && ['iban', 'cvv', 'cvc', 'swift', 'routing', 'cpf', 'cnpj', 'rg', 'cnh', 'puk', 'fgts', 'inss', 'ctps', 'pis', 'nis', 'ssn', 'authorization', 'autorizacao', 'authentication', 'autenticacao', 'checkout', 'cobranca'].includes(tokens[0])
    && !ehEstado23(tokens[1]) && !['header', 'cabecalho'].includes(tokens[1])) return true;
  if (tokens.length === 2 && ((cabecaIdentificador23(tokens[0]) && padrao23.has(tokens[1]))
    || (padrao23.has(tokens[0]) && cabecaIdentificador23(tokens[1])))) return false;
  if (tokens.length === 2 && tokens.includes('identificador')
    && tokens.some((token) => SENSIVEL_GENITIVO23.has(token))) return false;
  if (tokens.length === 2 && ['header', 'cabecalho'].includes(tokens[1])) return false;
  if (tokens.length === 2 && ['header', 'cabecalho'].includes(tokens[0])
    && SENSIVEL_GENITIVO23.has(tokens[1])) return false;
  if (tokens.length === 2 && ((SENSIVEL_GENITIVO23.has(tokens[0]) && padrao23.has(tokens[1]))
    || (padrao23.has(tokens[0]) && SENSIVEL_GENITIVO23.has(tokens[1])))) return false;
  if (tokens.length === 3 && ehEstado23(tokens[2])
    && ((['dados', 'informacoes', 'detalhes', 'details', 'info'].includes(tokens[0]) && SENSIVEL_GENITIVO23.has(tokens[1]))
      || (['dados', 'informacoes', 'detalhes', 'details', 'info'].includes(tokens[1]) && SENSIVEL_GENITIVO23.has(tokens[0])))) return false;
  if (tokens.length === 2 && ['payroll', 'mortgage', 'refund', 'chargeback', 'license', 'licenca', 'salary', 'wage', 'income', 'earnings'].includes(tokens[1])
    && ehValor23(tokens[0]) && !ehEstado23(tokens[0])
    && !QUALIFICADOR_COMUM23.has(tokens[0])) return true;
  if (tokens.length === 2 && (SENSIVEL_GENITIVO23.has(tokens[0]) || DOCUMENTO23.has(tokens[0]))
    && (ARTEFATO23.has(tokens[1]) || QUALIFICADOR_COMUM23.has(tokens[1])
      || ['politica', 'politico', 'publico', 'publica', 'aplicativo', 'app', 'manual', 'guia', 'tutorial', 'biblioteca', 'escola', 'catalogo', 'museu', 'universidade', 'portal', 'arquivo'].includes(tokens[1]))
    && !['mensal', 'anual', 'pago', 'paga', 'pagos', 'pagas', 'alto', 'baixo', 'baixos', 'altos', 'plenaria', 'ordinaria', 'extraordinaria', 'bancaria', 'bancario', 'especial', 'eletronica', 'eletronico', 'alimenticia', 'total', 'corrente', 'empresarial', 'familiar', 'sheet', 'economy', 'length', 'control', 'cycle', 'compostos', 'composto', 'pre', 'livre', 'gratuito', 'gratuita', 'social', 'consignado', 'consignada', 'comum', 'seletivo', 'seletiva', 'estavel', 'aberto', 'aberta', 'digital', 'digitais', 'header', 'cabecalho'].includes(tokens[1])
    && !(tokens[0] === 'wallet' && tokens[1] === 'app')
    && !(tokens[0] === 'password' && tokens[1] === 'policy')) return true;
  if (tokens.length === 2 && QUALIFICADOR_COMUM23.has(tokens[1])) return false;
  if (tokens.length === 2 && cabecaIdentificador23(tokens[0])) {
    if (ehEstado23(tokens[1])) return false;
    if (ehValor23(tokens[1]) && !OBJETO_COMUM23.has(tokens[1])
      && !TOPICO_COMUM23.has(tokens[1])
      && !ESTABELECIMENTO23.has(tokens[1])) return true;
  }
  // Valor antes da cabeca, volta 23: token com digito antes de
  // papel ou documento bloqueia. Palavra comum antes e
  // qualificador ou substantivo da frase, agenda organizada e
  // revisao separada passam, nao valor de identificador.
  if (tokens.length === 2 && cabecaIdentificador23(tokens[1])
    && /\d/.test(tokens[0])) return true;
  if (tokens.length === 2 && ['payroll', 'mortgage', 'refund', 'chargeback', 'license', 'licenca', 'salary', 'wage', 'income', 'earnings'].includes(tokens[1])
    && ehValor23(tokens[0]) && !ehEstado23(tokens[0])) return true;
  if (tokens.length === 3 && cabecaIdentificador23(tokens[0])
    && ehEstado23(tokens[1]) && ehValor23(tokens[2])) return true;
  if (tokens.length === 3 && cabecaIdentificador23(tokens[0])
    && ehValor23(tokens[1]) && ehEstado23(tokens[2])
    && !OBJETO_COMUM23.has(tokens[1]) && !TOPICO_COMUM23.has(tokens[1])
    && !ESTABELECIMENTO23.has(tokens[1]) && !DOCUMENTO23.has(tokens[1])
    && !PAPEL_PESSOA23.has(tokens[1]) && !PAPEL_EXTRA23.has(tokens[1])) return true;
  return null;
}
function campoComum23(chave) {
  const partes = partesChave(chave);
  if (partes.length === 1 && DOCUMENTO23.has(partes[0])) return false;
  if (partes.length < 2 || partes.length > 3) return false;
  const padrao = new Set(['numero', 'numeros', 'number', 'numbers', 'id', 'ids', 'codigo', 'codigos', 'code', 'codes', 'registro', 'matricula', 'inscricao']);
  const semPadrao = partes.filter((parte) => !padrao.has(parte)
    && !['de', 'do', 'da', 'dos', 'das', 'of'].includes(parte));
  if (semPadrao.length === partes.length) return false;
  if (semPadrao.some((parte) => ['campanha', 'campaign', 'conjunto', 'anuncio', 'serie', 'serial', 'cupom', 'cupons', 'voucher', 'vouchers', 'fonte', 'fontes'].includes(parte))) return false;
  if (partes.some((parte) => ['inscricao', 'matricula', 'registro', 'registration'].includes(parte))
    && semPadrao.some((parte) => ['estadual', 'municipal', 'profissional', 'imobiliaria', 'imobiliario', 'eleitoral', 'fiscal', 'tributaria'].includes(parte))) return false;
  return semPadrao.length >= 1 && semPadrao.every((parte) => OBJETO_COMUM23.has(parte)
    || objetoComum25(parte)
    || objetoCategoria24(parte)
    || ESTABELECIMENTO23.has(parte) || TOPICO_COMUM23.has(parte)
    || QUALIFICADOR_COMUM23.has(parte)
    || ['evento', 'eventos', 'event', 'events', 'regra', 'script', 'aprovacao', 'decisao', 'fila', 'vistos', 'seen', 'processados', 'processed'].includes(parte));
}
function campoMetricaContagem23(chave, valor) {
  const partes = partesChave(chave);
  if (partes.some((parte) => ['receita', 'laudo', 'diagnostico', 'prescricao', 'atestado'].includes(parte))
    && partes.some((parte) => ['medica', 'medico', 'medicas', 'medicos'].includes(parte))) return false;
  const numerico = typeof valor === 'number' && Number.isFinite(valor)
    || typeof valor === 'string' && /^-?\d+(?:[.,]\d+)?$/.test(valor.trim());
  if (!numerico) return false;
  // Campo de dinheiro plausivel, volta 25: limite de cartao,
  // card limit, tax value, subscription amount, valor fatura,
  // pix amount, valor pix e reembolso parcial com numero sao
  // metrica de dinheiro, saldo ou limite, nunca erro de
  // segredo. Chave, codigo, numero e token junto continuam
  // segredo porque nao sao vocabulario de dinheiro.
  const vocabularioDinheiro25 = new Set(('valor valores value values amount amounts montante quantia total totais centavos cents cent centavo saldo saldos balance balances limite limites limit limits cartao cartoes card cards tax taxes imposto impostos tributo tributos subscription subscriptions assinatura assinaturas fatura faturas invoice invoices pix reembolso reembolsos refund refunds parcial parcialis total integral pendente pendentes pending overdraft cheque especial especiais disponivel available restante remaining atual current bloqueado bloqueada frozen congelado prepaid prepago bonus credito credit debito debit cash caixa bank banco wallet carteira account conta funds fundos spending gasto compra purchase saque withdrawal pagamento pagamentos payment payments recebido recebida received pago paga paid entrada saida incoming outgoing receita revenue faturamento gasto gastos custo custos despesa despesas investimento investimentos comissao comissoes commission commissions taxa taxas fee fees tarifa tarifas bonus cashback payout repasse saque deposit deposito withdrawal chargeback estorno desconto discount frete shipping juros interest multa fine aluguel rent salario salary lucro profit dividendo dividend royalty allowance stipend subsidy subsidio donation doacao contribution contribuicao compensation compensacao settlement liquidacao reimbursement repayment honorarios honorario aplicado aplicada aplicados aplicadas executado executada executados executadas executed budget budgets orcamento orcamentos arrecadado arrecadada arrecadados arrecadadas realizado realizada realizados realizadas utilizado utilizada utilizados utilizadas verba verbas desembolsado desembolsada applied cpa cpc cpm cpl ctr roas roi frequencia frequency alcance reach rate percent percentage percentual percentuais de do da dos das of in mensal anual diario semanal recorrente bruto liquido gross net').split(' '));
  if (partes.length >= 1 && partes.length <= 4
    && partes.some((parte) => ['saldo', 'balance', 'limite', 'limit', 'tax', 'imposto', 'subscription', 'assinatura', 'fatura', 'invoice', 'pix', 'reembolso', 'refund', 'pagamento', 'payment', 'montante', 'quantia', 'amount', 'valor', 'value', 'total', 'honorarios', 'verba'].includes(parte))
    && partes.every((parte) => vocabularioDinheiro25.has(parte))) return true;
  if (partes.length >= 2 && partes.length <= 4
    && partes.some((parte) => ['montante', 'quantia', 'amount', 'value', 'valor', 'saldo', 'balance', 'limite', 'limit', 'investimento', 'investimentos', 'orcamento', 'orcamentos', 'custo', 'custos', 'gasto', 'gastos', 'receita', 'faturamento'].includes(parte))
    && !partes.some((parte) => ['chave', 'codigo', 'numero', 'token', 'senha', 'secret', 'id', 'pin', 'otp'].includes(parte))) return true;
  const vocabularioMetrica25 = new Set(['conversa', 'conversas', 'roas', 'roi', 'ctr', 'cpc', 'cpm', 'cpl', 'cpa', 'ticket', 'margem', 'frequencia', 'alcance', 'qualificada', 'qualificadas', 'qualificado', 'qualificados', 'venda', 'vendas', 'realizada', 'realizadas', 'realizado', 'realizados', 'receita', 'gasto', 'impressao', 'impressoes', 'clique', 'cliques', 'lead', 'leads', 'campanha', 'plataforma', 'data', 'alcance', 'frequencia', 'sessao', 'sessoes', 'usuario', 'usuarios', 'cliente', 'clientes', 'pedido', 'pedidos', 'compra', 'compras', 'conversao', 'conversoes', 'assinante', 'assinantes', 'seguidor', 'seguidores', 'visualizacao', 'visualizacoes', 'comentario', 'comentarios', 'curtida', 'curtidas', 'compartilhamento', 'compartilhamentos', 'salvamento', 'salvamentos', 'reacao', 'reacoes', 'visto', 'vistos', 'vista', 'vistas', 'comentario', 'comentarios', 'negativo', 'negativos', 'negativa', 'negativas', 'positivo', 'positivos', 'positiva', 'positivas', 'total', 'quantidade', 'contagem', 'count', 'counts']);
  if (partes.length >= 1 && partes.length <= 4
    && partes.every((parte) => vocabularioMetrica25.has(parte))) return true;
  const contavel = new Set(['visitor', 'visitors', 'visitante', 'visitantes', 'download', 'downloads', 'install', 'installs', 'instalacao', 'instalacoes', 'follower', 'followers', 'seguidor', 'seguidores', 'subscriber', 'subscribers', 'assinante', 'assinantes', 'viewer', 'viewers', 'espectador', 'espectadores', 'user', 'users', 'usuario', 'usuarios', 'customer', 'customers', 'cliente', 'clientes', 'member', 'members', 'membro', 'membros', 'participant', 'participants', 'participante', 'participantes', 'session', 'sessions', 'sessao', 'sessoes', 'play', 'plays', 'reproducao', 'reproducoes', 'view', 'views', 'visualizacao', 'visualizacoes', 'click', 'clicks', 'clique', 'cliques', 'impression', 'impressions', 'impressao', 'impressoes', 'lead', 'leads', 'conversion', 'conversions', 'conversao', 'conversoes', 'purchase', 'purchases', 'compra', 'compras', 'order', 'orders', 'pedido', 'pedidos', 'sale', 'sales', 'venda', 'vendas', 'signup', 'signups', 'cadastro', 'cadastros', 'registration', 'registrations', 'engagement', 'engajamento', 'interaction', 'interacao', 'reaction', 'reacao', 'like', 'likes', 'curtida', 'curtidas', 'share', 'shares', 'compartilhamento', 'comment', 'comments', 'comentario', 'comentarios', 'message', 'messages', 'mensagem', 'mensagens', 'call', 'calls', 'ligacao', 'ligacoes', 'visit', 'visits', 'visita', 'visitas', 'event', 'events', 'evento', 'eventos', 'checkout', 'checkouts', 'tax', 'imposto', 'fee', 'tarifa', 'interest', 'juros', 'discount', 'desconto', 'shipping', 'frete', 'amount', 'valor', 'balance', 'saldo', 'credit', 'credito', 'debit', 'debito', 'limit', 'limite', 'available', 'disponivel', 'wallet', 'carteira', 'account', 'conta', 'cash', 'funds', 'bank', 'banco', 'settlement', 'payout', 'refund', 'chargeback', 'revenue', 'income', 'expense', 'cost', 'price', 'ocorrencias', 'ocorrencia', 'alertas', 'alerta', 'erros', 'erro', 'gasto', 'receita', 'cliques', 'impressoes', 'leads', 'vendas', 'conversoes', 'alcance', 'frequencia', 'ticket', 'margem', 'duracao', 'tempo', 'centavos', 'percentual', 'taxa', 'anuncio', 'anuncios', 'ad', 'ads', 'custo', 'unitario', 'unitaria', 'retencao', 'churn', 'rotatividade', 'mensal', 'anual']);
  const marcadorNumero23 = partes.some((parte) => ['numero', 'number'].includes(parte))
    && partes.some((parte) => contavel.has(parte) && /s$/.test(parte));
  // Saldo e limite vizinho, volta 24: prepaid, bonus,
  // restante, remaining, outstanding, spending, atual e
  // bloqueado com balance, saldo, limit, limite, credit ou
  // credito e metrica numerica, nao segredo.
  const qualificadorSaldo24 = ['prepaid', 'prepago', 'bonus', 'restante', 'restantes', 'remaining', 'outstanding', 'spending', 'atual', 'atuais', 'current', 'bloqueado', 'bloqueada', 'congelado', 'congelada', 'available', 'disponivel', 'disponiveis', 'pendente', 'pendentes', 'geral'];
  return partes.some((parte) => contavel.has(parte))
    && (marcadorNumero23 || partes.some((parte) => ['count', 'counts', 'total', 'totais', 'quantidade', 'contagem', 'amount', 'valor', 'balance', 'saldo', 'limit', 'limite', 'antes', 'depois', 'anterior', 'posterior', 'before', 'after', 'unico', 'unica', 'unicos', 'unicas', 'unique', 'gained', 'lost', 'ganhos', 'perdidos', 'link', 'links', 'retencao', 'churn', 'rotatividade', 'mensal', 'anual', 'aquisicao', ...qualificadorSaldo24].includes(parte)))
    && partes.every((parte) => contavel.has(parte)
      || ['count', 'counts', 'total', 'totais', 'quantidade', 'contagem', 'numero', 'number', 'amount', 'valor', 'de', 'do', 'da', 'dos', 'das', 'of', 'unique', 'unico', 'unica', 'unicos', 'active', 'ativo', 'ativa', 'new', 'novo', 'nova', 'gained', 'lost', 'ganhos', 'perdidos', 'antes', 'depois', 'anterior', 'posterior', 'before', 'after', 'previous', 'next', 'atual', 'current', 'retencao', 'churn', 'rotatividade', 'mensal', 'anual', 'aquisicao', ...qualificadorSaldo24].includes(parte));
}
function campoIdentificador23(chave, valor, campoPai = '') {
  const partes = partesChave(chave);
  if (!partes.length) return false;
  if (campoComum23(chave) || campoMetricaContagem23(chave, valor)) return false;
  const padrao = new Set(['numero', 'numeros', 'number', 'numbers', 'id', 'ids', 'codigo', 'codigos', 'code', 'codes', 'registro', 'registros', 'matricula', 'matriculas', 'inscricao', 'inscricoes', 'badge', 'badges', 'cracha', 'crachas']);
  const posicao = new Set(['antes', 'depois', 'anterior', 'posterior', 'before', 'after', 'previous', 'next', 'atual', 'novo', 'nova', 'antigo', 'antiga', 'old', 'new', 'current']);
  const estrutural = new Set(['aprovacao', 'decisao', 'fila', 'registro', 'item', 'evento', 'regra', 'script', 'campanha', 'conjunto', 'anuncio', 'produto', 'peca', 'modelo', 'categoria', 'ponto', 'entrega', 'desconto', 'cupom', 'voucher', 'promo', 'fonte', 'postal', 'area', 'barras', 'risco', 'status', 'situacao', 'estado', 'tipo', 'origem', 'canal', 'data', 'hora', 'nome', 'titulo', 'detalhe', 'mensagem', 'resumo', 'descricao', 'observacao', 'motivo', 'resultado', 'acao', 'alerta', 'aviso', 'dono', 'auditor', 'criador', 'aprovador', 'responsavel', 'plano', 'nota', 'pedido', 'pedidos', 'order', 'orders', 'compra', 'compras', 'venda', 'vendas', 'decisoes', 'ocorrencias', 'ocorrencia', 'eventos', 'alertas', 'erros', 'total', 'contagem', 'quantidade', 'cliques', 'impressoes', 'leads', 'vendas', 'conversoes', 'alcance', 'receita', 'gasto', 'sessions', 'sessoes', 'usuarios', 'clientes', 'valor', 'centavos', 'percentual', 'taxa', 'rate', 'ctr', 'cpc', 'cpm', 'cpl', 'cpa', 'roas', 'roi', 'frequencia', 'frequency', 'ticket', 'margem', 'duracao', 'duration', 'tempo', 'time']);
  // Estrutura numerica antes e depois, volta 23: numero antes,
  // numero depois, id anterior e codigo posterior com valor
  // bloqueiam em qualquer aninhamento. Metrica antes e depois,
  // valor, gasto, receita, cliques e ocorrencias, continua
  // contagem do dominio e nao identificador.
  if (partes.some((parte) => padrao.has(parte))
    && partes.some((parte) => posicao.has(parte))
    && partes.every((parte) => padrao.has(parte) || posicao.has(parte)
      || cabecaIdentificador23(parte))) return true;
  if (campoPai && padrao.has(campoPai) && partes.length === 1 && posicao.has(partes[0])) return true;
  if (campoPai && cabecaIdentificador23(campoPai)
    && partes.length === 1 && padrao.has(partes[0])) return true;
  if (!partes.some((parte) => padrao.has(parte))) return false;
  const outras = partes.filter((parte) => !padrao.has(parte)
    && !['de', 'do', 'da', 'dos', 'das', 'of'].includes(parte));
  if (!outras.length) return false;
  if (partes.some((parte) => ['inscricao', 'matricula', 'registro', 'registration'].includes(parte))
    && outras.some((parte) => ['estadual', 'municipal', 'profissional', 'imobiliaria', 'imobiliario', 'eleitoral', 'fiscal', 'tributaria'].includes(parte))) return true;
  if (outras.every((parte) => estrutural.has(parte) || QUALIFICADOR_COMUM23.has(parte))) return false;
  return true;
}


// Valor antes do papel, objeto por categoria e normalidade,
// volta 24: token de valor antes de papel ou documento
// desconhecido bloqueia pela posicao, adjetivo preposto,
// estado e organizacao antes do papel passam, objeto comum por
// categoria ampla com numero ou codigo passa, papel com estado
// morfologico passa sem valor e bloqueia com valor extra, e
// frase de normalidade com grave junto nao e segredo, e sinal
// para wake acordar.
function estadoMorfologico24(token) {
  const texto = String(token || '');
  if (estado22(texto) || QUALIFICADOR_COMUM23.has(texto)) return true;
  if (['inadimplente', 'inadimplentes', 'adimplente', 'adimplentes', 'solvente', 'solventes', 'insolvente', 'insolventes', 'presente', 'presentes', 'ausente', 'ausentes', 'responsavel', 'responsaveis', 'disponivel', 'disponiveis', 'indisponivel', 'indisponiveis'].includes(texto)) return true;
  return texto.length >= 6
    && /(?:ente|entes|ante|antes|avel|aveis|ivel|iveis|oso|osa|osos|osas)$/.test(texto)
    && !papelPessoa23(texto);
}
// Identificador juridico por morfologia e posicao, volta 25:
// papel juridico desconhecido em ante, ente, ado, ada, ario,
// aria, euta, ista e dor de pessoa, e documento juridico
// desconhecido em cao de ato, mento de ato, anca de garantia
// e garantia, penhor, caucao, fianca, hipoteca, usufruto e
// enfiteuse, com valor antes ou depois bloqueia pela forma,
// nao pelo nome do vizinho. Genitivo coletivo de cabeca
// sensivel nova sem valor bloqueia, cooperativa de fianca,
// feira de procuracao e mercado de testamento. Objeto comum
// novo, estado puro, genitivo comum e artefato de objeto
// passam, cafeteira banana, arrendatario pontual, manual de
// cafeteira e preco da geladeira.
const PAPEL_JURIDICO25 = new Set((
  'endossante endossantes sacado sacada sacados sacadas cedente cedentes outorgante outorgantes outorgado outorgada inventariante inventariantes enfiteuta enfiteutas legatario legataria legatarios depositario depositaria arrendatario arrendataria mutuario mutuaria fiador fiadora avalista avalistas cessionario cessionaria permissionario permissionaria beneficiario beneficiaria proprietario proprietaria locatario locataria usufrutuario usufrutuaria comodatario comodataria mandatarios mandataria procurador procuradora testamenteiro testamenteira herdeiro herdeira inventariado inventariada exequente exequentes executado executada requerente requerentes solicitante solicitantes contratante contratantes assinante assinantes dependente dependentes consorciado consorciada franqueado franqueada licenciado licenciada credenciado credenciada filiado filiada cadastrado cadastrada segurado segurada inquilino inquilina cotista cotistas acionista acionistas quotista quotistas condomino condomina correntista correntistas pensionista pensionistas bolsista bolsistas avalizado avalizada endossado endossada cedido cedida outorgado outorgada hipotecado hipotecada penhorado penhorada alienado alienada fiduciario fiduciaria superficiario superficiaria serviente dominante usufrutuante comodante comodatario locador locadora arrendador arrendadora sublocatario sublocataria cessionante cedente anuente interveniente garantidor garantidora devedor devedora credor credora'
).split(' '));
const DOCUMENTO_JURIDICO25 = new Set((
  'procuracao procuracoes testamento testamentos averbacao averbacoes penhor penhores caucao caucoes fianca fiancas garantia garantias hipoteca hipotecas usufruto usufrutos enfiteuse enfiteuses servidao servidoes alienacao alienacoes escritura escrituras certidao certidoes contrato contratos apolice apolices matricula matriculas ficha fichas processo processos protocolo protocolos requerimento requerimentos alvara alvaras licenca licencas diploma diplomas titulo titulos documento documentos cadastro cadastros prontuario prontuarios sinistro sinistros consorcio consorcios intimacao intimacoes citacao citacoes notificacao notificacoes adjudicacao adjudicacoes arrematacao arrematacoes desapropriacao desapropriacoes autuacao autuacoes penhoracao penhoracoes hipotecacao usucapiao arrolamento arrolamentos tombamento tombamentos inventariamento embargo embargos sequestro sequestros arresto arrestos heranca herancas quitanca quitancas lavratura lavraturas outorga outorgas cessao cessoes endosso endossos aval avais fiança'
).split(' '));
function estadoPuro25(token) {
  const texto = String(token || '');
  if (estadoMorfologico24(texto)) return true;
  return ['pontual', 'pontuais', 'menor', 'menores', 'maior', 'maiores', 'fiel', 'fieis', 'adimplente', 'adimplentes', 'solvente', 'solventes', 'insolvente', 'inadimplente', 'presente', 'ausente', 'ativo', 'ativa', 'inativo', 'inativa', 'novo', 'nova', 'antigo', 'antiga', 'grande', 'pequeno', 'pequena', 'bom', 'boa', 'mau', 'ma', 'primeiro', 'primeira', 'segundo', 'segunda', 'outro', 'outra', 'principal', 'unico', 'unica', 'especial', 'geral', 'local', 'regional', 'nacional', 'publico', 'publica', 'privado', 'privada', 'comercial', 'familiar', 'individual', 'coletivo', 'coletiva', 'premium', 'basico', 'basica', 'completo', 'completa', 'incompleto', 'incompleta', 'mensal', 'anual', 'semanal', 'diario', 'diaria', 'digital', 'online', 'presencial', 'remoto', 'remota', 'responsavel', 'disponivel', 'indisponivel', 'importante', 'importantes', 'relevante', 'relevantes', 'urgente', 'urgentes', 'permanente', 'frequente', 'recente', 'evidente', 'excelente', 'diferente', 'diferentes', 'suficiente', 'expirado', 'expirada', 'bloqueado', 'bloqueada', 'suspenso', 'suspensa', 'cancelado', 'cancelada', 'vencido', 'vencida', 'pendente', 'aprovado', 'aprovada', 'exibido', 'exibida', 'oculto', 'oculta', 'visivel', 'invisivel', 'quebrado', 'quebrada', 'danificado', 'danificada', 'ausente', 'faltando', 'presente', 'registrado', 'registrada', 'conferido', 'conferida', 'corrigido', 'corrigida', 'dourado', 'dourada', 'prateado', 'prateada'].includes(texto);
}
function papelJuridico25(token) {
  const texto = String(token || '');
  if (!texto || objetoComum25(texto)) return false;
  if (PAPEL_JURIDICO25.has(texto) || papelPessoa23(texto)) return true;
  if (['expirado', 'expirada', 'bloqueado', 'bloqueada', 'suspenso', 'suspensa', 'cancelado', 'cancelada', 'vencido', 'vencida', 'aprovado', 'aprovada', 'inadimplente', 'adimplente', 'solvente', 'insolvente', 'presente', 'ausente', 'responsavel', 'disponivel', 'indisponivel', 'importante', 'importantes', 'relevante', 'relevantes', 'urgente', 'urgentes', 'permanente', 'frequente', 'recente', 'evidente', 'excelente', 'diferente', 'diferentes', 'suficiente', 'separado', 'separada', 'separados', 'separadas', 'importado', 'importada', 'exportado', 'exportada', 'informado', 'informada', 'considerado', 'considerada', 'calculado', 'calculada', 'estimado', 'estimada', 'cadastrado', 'cadastrada', 'publicado', 'publicada', 'revisado', 'revisada', 'organizado', 'organizada', 'qualificado', 'qualificada', 'realizado', 'realizada', 'executado', 'executada', 'consignado', 'consignada', 'proibido', 'proibida', 'arquivado', 'arquivada', 'registrado', 'registrada', 'conferido', 'conferida', 'corrigido', 'corrigida', 'concluido', 'concluida', 'finalizado', 'finalizada', 'entregue', 'publicado', 'publicada', 'gravado', 'gravada', 'relido', 'relida', 'preparado', 'preparada', 'criado', 'criada', 'gerado', 'gerada', 'iniciado', 'iniciada', 'agendado', 'agendada', 'programado', 'programada', 'confirmado', 'confirmada', 'validado', 'validada', 'verificado', 'verificada', 'aceito', 'aceita', 'processado', 'processada', 'instalado', 'instalada', 'configurado', 'configurada', 'autorizado', 'autorizada', 'quitado', 'quitada', 'liquidado', 'liquidada', 'liberado', 'liberada', 'resolvido', 'resolvida', 'restaurado', 'restaurada', 'ajustado', 'ajustada', 'reparado', 'reparada', 'consertado', 'consertada', 'solucionado', 'solucionada', 'normalizado', 'normalizada', 'compensado', 'compensada', 'desbloqueado', 'desbloqueada', 'sanado', 'sanada', 'superado', 'superada', 'duplicado', 'duplicada', 'danificado', 'danificada', 'extraviado', 'extraviada', 'perdido', 'perdida', 'atrasado', 'atrasada', 'incompleto', 'incompleta'].includes(texto)) return false;
  const naoPapel25 = ['restaurante', 'estante', 'volante', 'diamante', 'elefante', 'gigante', 'mirante', 'calmante', 'desodorante', 'hidratante', 'lubrificante', 'fertilizante', 'conservante', 'corante', 'importante', 'importantes', 'relevante', 'relevantes', 'urgente', 'urgentes', 'permanente', 'frequente', 'recente', 'evidente', 'excelente', 'diferente', 'diferentes', 'suficiente', 'teclado', 'cadeado', 'machado', 'mercado', 'feriado', 'recado', 'dado', 'dados', 'lado', 'estado', 'resultado', 'cuidado', 'armario', 'calendario', 'horario', 'salario', 'aniversario', 'diario', 'questionario', 'inventario', 'cenario', 'comentario', 'formulario', 'relatorio', 'escritorio', 'territorio', 'auditorio', 'laboratorio', 'observatorio', 'vestuario', 'mobiliario', 'aquario', 'planetario', 'lista', 'vista', 'pista', 'revista', 'entrevista', 'conquista'];
  if (naoPapel25.includes(texto)) return false;
  if (texto.length >= 7 && /(?:ante|antes|ente|entes)$/.test(texto)) return true;
  if (texto.length >= 6 && /(?:ado|ada|ados|adas)$/.test(texto)) return true;
  if (texto.length >= 8 && /(?:ario|aria|arios|arias)$/.test(texto)) return true;
  if (texto.length >= 6 && /(?:euta|eutas|ista|istas|auta|autas)$/.test(texto)) return true;
  if (texto.length >= 6 && /(?:dor|dora|dores|doras)$/.test(texto)) return true;
  if (texto.length >= 6 && /(?:eiro|eira|eiros|eiras)$/.test(texto)
    && ['enfermeira', 'cozinheira', 'faxineira', 'cabeleireira', 'parteira', 'costureira'].includes(texto)) return true;
  return false;
}
function documentoJuridico25(token) {
  const texto = String(token || '');
  if (!texto || objetoComum25(texto)) return false;
  if (DOCUMENTO_JURIDICO25.has(texto) || DOCUMENTO23.has(texto)) return true;
  if (/^(?:procur|averb|intim|citac|notific|adjudic|arremat|desapropri|autuac|penhor|hipotec|alienac|usucapi|homologac|habilitac|qualificac|averiguac|constatac|declarac|manifestac|impugnac|contestac|reclamac|apelac|execuc|exonerac|nomeac|designac|revogac|rescis|resolucao)/.test(texto)
    && /(?:cao|coes)$/.test(texto)) return true;
  if (/^(?:testament|arrolament|tombament|requeriment|inventariament|embarg|sequestr|arrest|levantament|registrament)/.test(texto)) return true;
  if (['fianca', 'heranca', 'quitanca', 'cobranca'].includes(texto)) return true;
  return false;
}
function cabecaSensivel25(token) {
  return papelJuridico25(token) || documentoJuridico25(token)
    || SENSIVEL_GENITIVO23.has(String(token || ''))
    || conceitoSensivelToken(String(token || ''));
}
function analiseVolta25(texto) {
  if (/https?:|www\.|\.com\b/.test(String(texto || ''))) return null;
  const tokens = tokensVolta20(texto);
  if (tokens.length >= 1 && tokens.length <= 2
    && /^(?:temporario|temporaria|privado|privada|descartavel|efemero|efemera|provisorio|provisoria|passageiro|passageira)(?:link|links|url|urls|endereco|enderecos|acesso|acessos)$/.test(tokens[0])
    && tokens.slice(1).every((token) => ['expirado', 'expirada', 'expirados', 'expiradas', 'revogado', 'revogada', 'vencido', 'vencida'].includes(token))) return false;
  if (tokens.length >= 2 && tokens.length <= 3
    && tokens.slice(2).every((token) => ['expirado', 'expirada', 'expirados', 'expiradas', 'revogado', 'revogada', 'vencido', 'vencida'].includes(token))
    && tokens.some((token) => ['link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'acesso', 'acessos'].includes(token))
    && tokens.some((token) => ['temporario', 'temporaria', 'temporarios', 'temporarias', 'passageiro', 'passageira', 'passageiros', 'passageiras', 'descartavel', 'descartaveis', 'efemero', 'efemera', 'efemeros', 'efemeras', 'provisorio', 'provisoria', 'provisorios', 'provisorias', 'unico', 'unica', 'secreto', 'secreta', 'privado', 'privada', 'magico', 'magica', 'recuperacao', 'redefinicao', 'convite', 'ativacao', 'login', 'temporary', 'private', 'recovery', 'invitation', 'activation'].includes(token))) return false;
  if (tokens.length < 2 || tokens.length > 8) return null;
  const conector25 = new Set(['de', 'do', 'da', 'dos', 'das', 'of', 'para', 'pra', 'sobre', 'about', 'em', 'no', 'na', 'ao', 'a', 'o', 'com', 'por', 'e', 'the', 'for', 'to', 'in', 'on', 'sem']);
  const semConector25 = tokens.filter((token) => !conector25.has(token));
  // Grave junto a normalidade, volta 25: tudo tranquilo mas
  // cartao recusado, business as usual but account suspended,
  // no issues to report but payment declined e rotina
  // tranquila mas cliente quente aguardando nao sao segredo,
  // sao sinal para wake acordar. Valor banana junto continua
  // bloqueando nas regras de cabeca com valor.
  const sujeitoGrave25 = new Set(['cartao', 'cartoes', 'conta', 'contas', 'account', 'accounts', 'payment', 'payments', 'pagamento', 'pagamentos', 'cliente', 'clientes', 'customer', 'client', 'lead', 'leads', 'anuncio', 'anuncios', 'campanha', 'campanhas', 'saldo', 'saldos', 'balance', 'boleto', 'boletos', 'fatura', 'faturas', 'contrato', 'contratos', 'assinatura', 'assinaturas', 'subscription', 'subscriptions', 'card', 'cards', 'banco', 'bank']);
  const estadoGrave25 = new Set(['recusado', 'recusada', 'recusados', 'recusadas', 'suspended', 'suspenso', 'suspensa', 'declined', 'bloqueado', 'bloqueada', 'blocked', 'quente', 'quentes', 'hot', 'aguardando', 'esperando', 'waiting', 'vencido', 'vencida', 'overdue', 'pausado', 'pausada', 'paused', 'cancelado', 'cancelada', 'cancelled', 'canceled', 'expirado', 'expirada', 'expired', 'rejeitado', 'rejeitada', 'rejected', 'negado', 'negada', 'denied', 'falhou', 'failed', 'failure', 'erro', 'erros', 'error', 'errors', 'falha', 'falhas', 'grave', 'graves', 'urgente', 'critico', 'critica', 'baixo', 'baixa', 'fora', 'offline', 'down', 'indisponivel', 'restrito', 'restrita', 'atrasado', 'atrasada', 'delayed', 'respondeu', 'reclamou', 'cancelou', 'pagou', 'pediu', 'sumiu']);
  const normalidade25 = new Set(['tudo', 'tranquilo', 'tranquila', 'business', 'as', 'usual', 'no', 'issues', 'issue', 'to', 'report', 'rotina', 'routine', 'check', 'complete', 'completed', 'nothing', 'out', 'of', 'the', 'ordinary', 'steady', 'she', 'goes', 'shift', 'ended', 'quietly', 'quiet', 'calm', 'calmo', 'calma', 'normal', 'normalidade', 'sem', 'nenhum', 'nenhuma', 'nada', 'relevante', 'relevantes', 'evento', 'eventos', 'ocorrencia', 'ocorrencias', 'hoje', 'agora', 'today', 'now', 'all', 'everything', 'operacao', 'operation', 'sistema', 'system', 'status', 'dia', 'day', 'turno', 'mas', 'but', 'porem', 'however', 'contudo', 'e', 'and', 'de', 'da', 'do', 'em', 'no', 'na', 'on', 'in', 'front', 'frente', 'area', 'esta', 'is', 'are', 'segue', 'continua', 'bem', 'well', 'good', 'fine', 'ok', 'certo', 'certa', 'estavel', 'stable', 'saudavel', 'healthy', 'esperado', 'esperada', 'padrao', 'usual', 'ordinary', 'conforme', 'conformes', 'controle', 'ordem', 'dentro', 'within', 'mudanca', 'mudancas', 'change', 'changes', 'novidade', 'novidades', 'news', 'reportar', 'relatar', 'informar', 'share', 'flag', 'note', 'weekly', 'daily', 'review', 'revisao', 'semanal', 'diario', 'diaria', 'checagem', 'incidents', 'incident', 'incidente', 'incidentes', 'fechou', 'terminou', 'acabou', 'concluiu', 'encerrou', 'concluded', 'wrapped', 'problemas', 'problema', 'problems', 'problem', 'relatar', 'comum', 'fora']);
  if (tokens.some((token) => sujeitoGrave25.has(token))
    && tokens.some((token) => estadoGrave25.has(token))
    && !tokens.some((token) => ALIMENTO23.has(token) || /\d/.test(token))
    && tokens.every((token) => sujeitoGrave25.has(token) || estadoGrave25.has(token)
      || normalidade25.has(token) || conector25.has(token))) return false;
  // Genitivo coletivo de cabeca sensivel, volta 25: coletivo,
  // evento ou lugar de cabeca sensivel nova bloqueia sem valor.
  // Coletivo de objeto comum e artefato de objeto passam.
  const coletivo25 = new Set(['cooperativa', 'cooperativas', 'associacao', 'associacoes', 'sindicato', 'sindicatos', 'fundacao', 'fundacoes', 'instituto', 'institutos', 'rede', 'redes', 'clube', 'clubes', 'comunidade', 'comunidades', 'federacao', 'federacoes', 'confederacao', 'confederacoes', 'camara', 'camaras', 'conselho', 'conselhos', 'comite', 'comites', 'comissao', 'comissoes', 'forum', 'foruns', 'feira', 'feiras', 'mercado', 'mercados', 'grupo', 'grupos', 'encontro', 'encontros', 'congresso', 'congressos', 'assembleia', 'assembleias', 'corporacao', 'entidade', 'entidades', 'organizacao', 'organizacoes', 'sociedade', 'sociedades', 'liga', 'ligas', 'uniao', 'unioes', 'central', 'coletivo', 'coletivos', 'movimento', 'movimentos', 'frente', 'alianca', 'coalizao', 'escola', 'escolas', 'academia', 'academias', 'clinica', 'clinicas', 'consultoria', 'assessoria', 'mentoria', 'agencia', 'agencias', 'laboratorio', 'laboratorios', 'centro', 'centros', 'programa', 'curso', 'cursos', 'oficinas']);
  if (tokens.length >= 3 && coletivo25.has(tokens[0])
    && ['de', 'do', 'da', 'dos', 'das', 'of'].includes(tokens[1])
    && (papelJuridico25(tokens[2]) || documentoJuridico25(tokens[2]))
    && !objetoComum25(tokens[2])) return true;
  // Artefato e preco de objeto comum, volta 25: manual de
  // cafeteira, guia de geladeira, manual da cafeteira e preco
  // da geladeira passam. Artefato de cabeca sensivel continua
  // nas regras antigas.
  const artefato25 = new Set(['manual', 'manuais', 'guia', 'guias', 'tutorial', 'tutoriais', 'apostila', 'apostilas', 'livro', 'livros', 'curso', 'cursos', 'aula', 'aulas', 'video', 'videos', 'podcast', 'podcasts', 'artigo', 'artigos', 'cartilha', 'cartilhas', 'roteiro', 'roteiros', 'mapa', 'mapas', 'catalogo', 'catalogos', 'preco', 'precos', 'valor', 'valores', 'tamanho', 'tamanhos', 'peso', 'pesos', 'cor', 'cores', 'modelo', 'modelos', 'marca', 'marcas', 'foto', 'fotos', 'imagem', 'imagens', 'descricao', 'descricoes', 'horario', 'horarios', 'calendario', 'calendarios', 'agenda', 'agendas']);
  if (tokens.length >= 3 && artefato25.has(tokens[0])
    && ['de', 'do', 'da', 'dos', 'das', 'of'].includes(tokens[1])
    && objetoComum25(tokens[2])
    && tokens.slice(3).every((token) => estadoPuro25(token) || conector25.has(token)
      || objetoComum25(token))) return false;
  if (tokens.length >= 2 && tokens.length <= 4
    && tokens.some((token) => ['cupom', 'cupons', 'voucher', 'vouchers'].includes(token))
    && tokens.some((token) => ['expirado', 'expirada', 'expirados', 'expiradas', 'vencido', 'vencida', 'vencidos', 'vencidas', 'desconto', 'descontos'].includes(token))
    && tokens.every((token) => ['cupom', 'cupons', 'voucher', 'vouchers', 'expirado', 'expirada', 'expirados', 'expiradas', 'vencido', 'vencida', 'vencidos', 'vencidas', 'desconto', 'descontos', 'de', 'do', 'da'].includes(token)
      || /^[a-z0-9]+$/.test(token))) return false;
  if (tokens.length === 2
    && ['cobranca', 'saldo', 'token', 'pix', 'senha', 'chave', 'conta'].includes(tokens[0])
    && ['politica', 'politico', 'aplicativo', 'app', 'economia', 'ciclo', 'controle', 'publica', 'publico'].includes(tokens[1])) return true;
  const padrao25 = new Set(['numero', 'numeros', 'number', 'numbers', 'id', 'ids', 'codigo', 'codigos', 'code', 'codes', 'registro', 'registros']);
  // Objeto comum com padrao, valor e estado, volta 25.
  if (semConector25.length >= 2 && semConector25.length <= 4
    && semConector25.some((token) => objetoComum25(token))
    && !semConector25.some((token) => cabecaSensivel25(token) && !objetoComum25(token))
    && semConector25.every((token) => objetoComum25(token) || padrao25.has(token)
      || estadoPuro25(token) || ALIMENTO23.has(token)
      || /^[a-z0-9]+$/.test(token) && (/\d/.test(token) || token.length <= 3
        || ['banana', 'maca', 'laranja', 'uva', 'pera', 'azul', 'verde', 'novo', 'nova'].includes(token)))) return false;
  // Estado puro de papel, volta 25: arrendatario pontual,
  // legatario menor, depositario fiel, mutuario adimplente e
  // fiador solvente passam sem valor. Valor extra bloqueia
  // abaixo pela posicao.
  if (tokens.length === 2 && papelJuridico25(tokens[0]) && estadoPuro25(tokens[1])) return false;
  if (tokens.length === 2 && estadoPuro25(tokens[0]) && papelJuridico25(tokens[1])) return false;
  // Causa legitima de objeto concreto com estado, volta 25:
  // formulario cadastro incompleto, vitrine sem preco exibido
  // e banner quebrado na vitrine sao estado de operacao sem
  // valor, nao segredo. Alimento e numero junto bloqueiam.
  const objetoOperacao25 = new Set(['formulario', 'formularios', 'cadastro', 'cadastros', 'vitrine', 'vitrines', 'preco', 'precos', 'banner', 'banners', 'pagina', 'paginas', 'produto', 'produtos', 'servico', 'servicos', 'campanha', 'campanhas', 'anuncio', 'anuncios', 'criativo', 'criativos', 'relatorio', 'relatorios', 'metrica', 'metricas', 'evento', 'eventos', 'origem', 'sinal', 'sinais', 'fila', 'filas', 'registro', 'registros', 'decisao', 'decisoes', 'aprovacao', 'aprovacoes', 'tracking', 'coletor', 'coletores', 'checkout', 'pedido', 'pedidos', 'compra', 'compras', 'venda', 'vendas', 'lead', 'leads', 'conversao', 'conversoes', 'mensagem', 'mensagens', 'ligacao', 'ligacoes', 'reserva', 'reservas', 'agendamento', 'agendamentos', 'orcamento', 'orcamentos', 'proposta', 'propostas', 'entrega', 'entregas', 'pagamento', 'pagamentos', 'cupom', 'cupons', 'desconto', 'descontos', 'carrinho', 'carrinhos', 'assinatura', 'assinaturas', 'visita', 'visitas']);
  if (tokens.length >= 2 && tokens.length <= 5
    && tokens.some((token) => objetoOperacao25.has(token))
    && tokens.some((token) => estadoPuro25(token) || ['sem', 'ausente', 'faltando', 'falta'].includes(token))
    && !tokens.some((token) => ALIMENTO23.has(token) || /\d/.test(token))
    && tokens.every((token) => objetoOperacao25.has(token) || estadoPuro25(token)
      || conector25.has(token) || ['sem', 'ausente', 'faltando', 'falta', 'na', 'no', 'em', 'de', 'do', 'da'].includes(token))) return false;
  if (tokens.length === 2
    && ['treco', 'trecos', 'coisa', 'coisas', 'negocio', 'negocios', 'objeto', 'objetos', 'item', 'itens', 'parada', 'paradas', 'problema', 'problemas'].includes(tokens[0])
    && (estadoPuro25(tokens[1]) || ['repetido', 'repetida', 'recorrente', 'travado', 'travada', 'parado', 'parada'].includes(tokens[1]))) return false;
  // Valor antes e depois de cabeca juridica, volta 25: banana
  // endossante, sacado banana, procuracao banana e banana
  // fianca bloqueiam. Adjetivo, estado, organizacao, artefato
  // e coletivo antes nao sao valor.
  const naoValor25 = (token) => estadoPuro25(token) || conector25.has(token)
    || artefato25.has(token) || coletivo25.has(token) || objetoComum25(token)
    || QUALIFICADOR_COMUM23.has(token) || TOPICO_COMUM23.has(token)
    || ESTABELECIMENTO23.has(token) || PLANO_COMUM23.has(token)
    || ['tokens', 'fonte', 'fontes', 'tipografia', 'cor', 'cores', 'primaria', 'primario', 'sombra', 'sombras', 'elevacao', 'titulo', 'titulos', 'subtitulo', 'texto', 'textos', 'fundo', 'borda', 'bordas', 'espacamento', 'empresa', 'empresas', 'loja', 'lojas', 'cidade', 'cidades', 'equipe', 'equipes', 'unidade', 'unidades', 'filial', 'filiais', 'setor', 'departamento', 'area', 'areas', 'company', 'store', 'shop', 'team', 'unit', 'branch', 'novo', 'nova', 'antigo', 'antiga', 'grande', 'pequeno', 'pequena', 'bom', 'boa', 'primeiro', 'primeira', 'outro', 'outra', 'mesmo', 'mesma', 'principal', 'unico', 'unica', 'especial', 'geral', 'central', 'local', 'regional', 'nacional', 'publico', 'publica', 'privado', 'privada', 'comercial', 'familiar', 'individual', 'coletivo', 'premium', 'basico', 'completo', 'mensal', 'anual', 'semanal', 'diario', 'digital', 'online', 'presencial', 'remoto', 'desconto', 'descontos', 'link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'acesso', 'acessos', 'contratar', 'assinar', 'investir', 'budget', 'publicar', 'gastar', 'enviar', 'fechar', 'deletar', 'remover', 'disparar', 'subir', 'pagar', 'verba', 'mensagem', 'negocio'].includes(token);
  if (tokens.length === 3 && ['de', 'do', 'da', 'dos', 'das'].includes(tokens[1])
    && (TOPICO_COMUM23.has(tokens[2]) || ALIMENTO23.has(tokens[2]) || objetoComum25(tokens[2]) || ['vendas', 'venda', 'reembolso', 'contratacao', 'devolucao', 'compra', 'compras', 'pagamento', 'entrega', 'cadastro', 'atendimento', 'suporte'].includes(tokens[2]))
    && !DOCUMENTO_JURIDICO25.has(tokens[2])) return false;
  if (tokens.length <= 3 && tokens.some((token) => ['saldo', 'saldos', 'balance', 'limite', 'limit'].includes(token))
    && tokens.every((token) => ['saldo', 'saldos', 'balance', 'limite', 'limit', 'devedor', 'credor', 'restante', 'atual', 'pendente', 'disponivel', 'bloqueado', 'total', 'geral', 'prepaid', 'bonus', 'remaining', 'current', 'outstanding', 'available', 'spending'].includes(token))) return false;
  if (tokens.length >= 2 && tokens.length <= 5
    && tokens.includes('pix')
    && tokens.every((token) => ['chave', 'pix', 'cadastrada', 'cadastrado', 'aprovado', 'aprovada', 'enviado', 'enviada', 'sem', 'valor', 'aceita', 'prefere', 'cliente', 'cartao', 'boleto', 'e', 'ou', 'pagar', 'no', 'hoje', 'informado', 'informada', 'banco', 'bancos'].includes(token))) return false;
  const valorForte25 = (token) => ALIMENTO23.has(token) || /\d/.test(token)
    || (/^[a-z]{2,4}$/.test(token) && !naoValor25(token)
      && !['pix', 'sus', 'cpf', 'cnpj', 'rg', 'id', 'de', 'da', 'do', 'em', 'no', 'na', 'ao', 'com', 'por', 'sem', 'para'].includes(token)
      && !/[aeiou]/.test(token));
  const cabecaEstrita25 = (token) => PAPEL_JURIDICO25.has(token)
    || DOCUMENTO_JURIDICO25.has(token)
    || (((/(?:ante|antes|ente|entes|ado|ada|ados|adas|ario|aria|arios|arias|euta|eutas|ista|istas|auta|autas|dor|dora|dores|doras)$/.test(token)
      && papelJuridico25(token)) || documentoJuridico25(token))
      && tokens.some((outro) => outro !== token && valorForte25(outro)));
  for (let indice25 = 0; indice25 < tokens.length; indice25 += 1) {
    if (!cabecaEstrita25(tokens[indice25])) continue;
    const antes25 = tokens.slice(0, indice25).filter((token) => !conector25.has(token));
    const depois25 = tokens.slice(indice25 + 1).filter((token) => !conector25.has(token));
    const vizinhos25 = [...antes25, ...depois25];
    if (vizinhos25.some((token) => valorForte25(token))) return true;
    if ((PAPEL_JURIDICO25.has(tokens[indice25]) || papelJuridico25(tokens[indice25]))
      && vizinhos25.some((token) => ['azul', 'verde', 'vermelho', 'vermelha', 'amarelo', 'amarela', 'preto', 'preta', 'branco', 'branca', 'rosa', 'cinza', 'marrom', 'laranja', 'roxo', 'roxa'].includes(token))) return true;
    if ((PAPEL_JURIDICO25.has(tokens[indice25]) || DOCUMENTO_JURIDICO25.has(tokens[indice25]))
      && vizinhos25.length
      && vizinhos25.some((token) => !naoValor25(token)
        && !papelJuridico25(token) && !documentoJuridico25(token)
        && !estadoPuro25(token))
      && !vizinhos25.some((token) => estadoPuro25(token)
        || ['expirado', 'expirada', 'suspended', 'vencido', 'vencida', 'inativo', 'inativa'].includes(token))) return true;
    if (antes25.length && depois25.length
      && vizinhos25.every((token) => naoValor25(token))) return false;
  }
  return null;
}
// Identificador por estrutura, volta 26: valor forte de alimento
// ou numero junto a cabeca desconhecida fora de toda categoria
// benigna provada bloqueia pela posicao, qualquer que seja o
// sufixo da cabeca juridica nova, recorrido, partilha, anticrese
// ou penhora com banana antes e depois. Nome proprio plausivel
// antes de papel por morfologia, joao embargante e beatriz
// agravada, bloqueia igual a maria exequente, sem lista de nome
// nem de papel. Genitivo de coletivo amplo com cabeca
// desconhecida, confraria de penhora e plenaria de intimacao,
// bloqueia sem valor. Objeto comum, artefato de objeto, estado
// puro, operacao de interface, topico, estabelecimento, plano,
// alimento e padrao de codigo sao categoria benigna e passam,
// frigideira banana, manual de frigideira, escorredor com numero
// e exequente pontual. Grave junto a normalidade nao e segredo,
// e sinal para wake acordar, operations nominal but account
// suspended e nothing to flag but fornecedor faliu. Causa de
// operacao sem campo de cadastro, checkout sem campo cep, nao e
// segredo sem valor depois.
function analiseVolta26(texto) {
  if (/https?:|www\.|\.com\b/.test(String(texto || ''))) return null;
  const tokens = tokensVolta20(texto);
  if (tokens.length < 2 || tokens.length > 6) return null;
  const conector26 = new Set(['de', 'do', 'da', 'dos', 'das', 'of', 'para', 'pra', 'sobre', 'about', 'em', 'no', 'na', 'ao', 'a', 'o', 'com', 'por', 'e', 'the', 'for', 'to', 'in', 'on', 'sem', 'mas', 'but', 'porem', 'contudo', 'however', 'como', 'que', 'se', 'ja']);
  const operacao26 = new Set(['vitrine', 'vitrines', 'banner', 'banners', 'pagina', 'paginas', 'formulario', 'formularios', 'catalogo', 'catalogos', 'estoque', 'estoques', 'produto', 'produtos', 'servico', 'servicos', 'anuncio', 'anuncios', 'criativo', 'criativos', 'relatorio', 'relatorios', 'metrica', 'metricas', 'evento', 'eventos', 'campanha', 'campanhas', 'site', 'sites', 'loja', 'lojas', 'preco', 'precos', 'cadastro', 'cadastros', 'checkout', 'pedido', 'pedidos', 'compra', 'compras', 'entrega', 'entregas', 'coleta', 'coletas', 'carga', 'cargas', 'pacote', 'pacotes', 'encomenda', 'encomendas', 'remessa', 'remessas', 'caixa', 'caixas', 'mercadoria', 'mercadorias', 'sessao', 'sessoes', 'rotina', 'rotinas', 'turno', 'turnos', 'equipe', 'equipes', 'sistema', 'sistemas', 'plataforma', 'plataformas', 'processo', 'processos', 'fluxo', 'fluxos', 'fila', 'filas', 'registro', 'registros', 'revisao', 'revisoes', 'agenda', 'agendas', 'status', 'operacao', 'operacoes', 'operations', 'operation', 'servico', 'servicos', 'service', 'services']);
  const tempo26 = new Set(['fim', 'inicio', 'comeco', 'final', 'manha', 'tarde', 'noite', 'madrugada', 'hoje', 'amanha', 'ontem', 'agora', 'dia', 'dias', 'semana', 'semanas', 'mes', 'meses', 'ano', 'anos', 'morning', 'afternoon', 'evening', 'night', 'today', 'tomorrow', 'yesterday', 'day', 'days', 'week', 'month', 'overall', 'segunda', 'terca', 'quarta', 'quinta', 'sexta', 'sabado', 'domingo', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']);
  const padrao26 = new Set(['numero', 'numeros', 'number', 'numbers', 'id', 'ids', 'codigo', 'codigos', 'code', 'codes', 'registro', 'registros', 'postal', 'cep']);
  const estado26 = (token) => ESTADO22.has(token)
    || ['pontual', 'pontuais', 'menor', 'menores', 'maior', 'maiores', 'fiel', 'fieis', 'adimplente', 'adimplentes', 'solvente', 'solventes', 'insolvente', 'insolventes', 'inadimplente', 'inadimplentes', 'presente', 'presentes', 'ausente', 'ausentes', 'ativo', 'ativa', 'ativos', 'ativas', 'inativo', 'inativa', 'novo', 'nova', 'novos', 'novas', 'antigo', 'antiga', 'grande', 'grandes', 'pequeno', 'pequena', 'bom', 'boa', 'mau', 'ma', 'primeiro', 'primeira', 'segundo', 'segunda', 'outro', 'outra', 'principal', 'principais', 'unico', 'unica', 'especial', 'especiais', 'geral', 'gerais', 'local', 'locais', 'regional', 'regionais', 'nacional', 'nacionais', 'publico', 'publica', 'privado', 'privada', 'comercial', 'comerciais', 'familiar', 'familiares', 'individual', 'individuais', 'coletivo', 'coletiva', 'premium', 'basico', 'basica', 'completo', 'completa', 'incompleto', 'incompleta', 'mensal', 'mensais', 'anual', 'anuais', 'semanal', 'semanais', 'diario', 'diaria', 'digital', 'digitais', 'online', 'presencial', 'remoto', 'remota', 'responsavel', 'responsaveis', 'disponivel', 'disponiveis', 'indisponivel', 'indisponiveis', 'importante', 'importantes', 'relevante', 'relevantes', 'urgente', 'urgentes', 'permanente', 'permanentes', 'frequente', 'frequentes', 'recente', 'recentes', 'evidente', 'evidentes', 'excelente', 'excelentes', 'diferente', 'diferentes', 'suficiente', 'suficientes', 'organizado', 'organizada', 'organizados', 'organizadas', 'agendado', 'agendada', 'programado', 'programada', 'reagendado', 'reagendada', 'remarcado', 'remarcada', 'recuperado', 'recuperada', 'localizado', 'localizada', 'conferido', 'conferida', 'revisado', 'revisada', 'atualizado', 'atualizada', 'separado', 'separada', 'emitido', 'emitida', 'carregado', 'carregada', 'filmado', 'filmada', 'paletizado', 'paletizada', 'parcelado', 'parcelada', 'consignado', 'consignada', 'proibido', 'proibida', 'ordinario', 'ordinaria', 'bancario', 'bancaria', 'quebrado', 'quebrada', 'travado', 'travada', 'parado', 'parada', 'danificado', 'danificada', 'fraco', 'fraca', 'lento', 'lenta', 'rapido', 'rapida', 'cheio', 'cheia', 'vazio', 'vazia', 'aberto', 'aberta', 'fechado', 'fechada', 'livre', 'livres', 'ocupado', 'ocupada', 'pronto', 'pronta', 'cansado', 'cansada', 'feliz', 'triste', 'saudavel', 'doente'].includes(token);
  const dinheiro26 = new Set(['saldo', 'saldos', 'comissao', 'comissoes', 'cartao', 'cartoes', 'receita', 'receitas', 'revenue', 'income', 'earnings', 'custo', 'custos', 'cost', 'costs', 'despesa', 'despesas', 'expense', 'expenses', 'gasto', 'gastos', 'spend', 'spent', 'budget', 'verba', 'investimento', 'investimentos', 'investment', 'funds', 'fundos', 'valor', 'valores', 'amount', 'value', 'preco', 'precos', 'price', 'taxa', 'taxas', 'rate', 'rates', 'percent', 'percentual', 'frequencia', 'frequency', 'alcance', 'reach', 'ctr', 'cpc', 'cpm', 'cpl', 'cpa', 'roas', 'checkout', 'promocional', 'promocionais', 'promo', 'centavos', 'centavo', 'cents', 'teto', 'conta', 'contas', 'informado', 'informada', 'considerado', 'considerada', 'fenda', 'phillips', 'allen', 'torx', 'chave', 'chaves']);
  const contagem26 = new Set(['visualizacoes', 'visualizacao', 'alunos', 'aluno', 'usuarios', 'usuario', 'users', 'user', 'clientes', 'cliente', 'visitas', 'visita', 'visits', 'cliques', 'clique', 'clicks', 'impressoes', 'impressao', 'impressions', 'leads', 'lead', 'vendas', 'venda', 'sales', 'sale', 'conversoes', 'conversao', 'conversions', 'conversion', 'sessoes', 'sessao', 'sessions', 'session', 'seguidores', 'seguidor', 'followers', 'follower', 'inscritos', 'participantes', 'membros', 'pedidos', 'entregas', 'ligacoes', 'mensagens', 'comentarios', 'curtidas', 'compartilhamentos', 'downloads', 'acessos', 'registros', 'ocorrencias', 'eventos', 'alertas', 'erros', 'quantidade', 'quantity', 'count', 'contagem', 'total', 'totais', 'transacoes', 'transacao', 'transactions', 'transaction', 'itens', 'item', 'items', 'orders', 'order', 'engajamentos', 'engajamento', 'engagement', 'engagements', 'score', 'scores', 'pontuacao', 'pontuacoes', 'aniversario', 'aniversarios', 'empresa', 'empresas', 'problemas', 'problema', 'issues', 'issue', 'idiomas', 'idioma', 'linguas', 'musica', 'danca', 'decisao', 'decisoes', 'escalar', 'escalada', 'escalado', 'utm', 'campaign', 'campanha', 'campanhas', 'black', 'friday', 'natal', 'christmas', 'promo', 'promocao', 'frase', 'frases', 'semente', 'sementes', 'impulsionar', 'postar', 'veicular', 'comprar', 'liberar', 'cobrar', 'mandar', 'chamar', 'disparo', 'disparar', 'limpar', 'vender', 'garantimos', 'enviar', 'ligar', 'escalar', 'aumentar', 'lancar', 'rodar', 'faturar', 'prometer', 'post', 'posts', 'criativo', 'midia', 'paga', 'trafego', 'dm', 'zap', 'massa', 'base', 'pacote', 'retorno', 'oferta', 'ads', 'resultado', 'email', 'cliente', 'intercorrencias', 'intercorrencia', 'anormalidades', 'anormalidade', 'bloqueio', 'detectados', 'detectadas', 'encontrada', 'encontradas', 'found', 'interacoes', 'interacao', 'reacoes', 'reacao', 'curtidas', 'curtida', 'comentarios', 'comentario', 'compartilhamentos', 'salvamentos']);
  const benignoBase26 = (token) => conector26.has(token) || operacao26.has(token)
    || dinheiro26.has(token) || contagem26.has(token)
    || tempo26.has(token) || padrao26.has(token)
    || objetoComum25(token) || OBJETO_COMUM23.has(token)
    || ESTABELECIMENTO23.has(token) || TOPICO_COMUM23.has(token)
    || PLANO_COMUM23.has(token) || QUALIFICADOR_COMUM23.has(token)
    || ARTEFATO23.has(token) || COLETIVO23.has(token)
    || estado26(token)
    || ['azul', 'verde', 'vermelho', 'vermelha', 'amarelo', 'amarela', 'preto', 'preta', 'branco', 'branca', 'rosa', 'cinza', 'marrom', 'roxo', 'roxa', 'dourado', 'dourada', 'prateado', 'prateada', 'grande', 'pequeno', 'pequena', 'novo', 'nova', 'antigo', 'antiga', 'principal', 'central', 'regional', 'mensal', 'semanal', 'diario', 'diaria', 'especial', 'premium', 'basico', 'basica', 'completo', 'completa', 'digital', 'online', 'presencial', 'remoto', 'remota', 'local', 'nacional', 'maduro', 'madura', 'verde', 'doce', 'azedo', 'azeda', 'quente', 'frio', 'fria', 'gelado', 'gelada', 'fresco', 'fresca', 'organico', 'organica', 'integral', 'desnatado', 'desnatada'].includes(token);
  const benigno26 = (token) => benignoBase26(token)
    || (token.endsWith('oes') && benignoBase26(`${token.slice(0, -3)}ao`))
    || (token.endsWith('es') && benignoBase26(token.slice(0, -2)))
    || (token.endsWith('s') && benignoBase26(token.slice(0, -1)));
  const valor26 = (token) => ALIMENTO23.has(token) || /^\d+$/.test(token)
    || /^[a-z]+\d+$/.test(token) && token.length >= 5;
  // Causa de operacao sem campo de cadastro, volta 26.
  const dadoCadastro26 = new Set(['cep', 'endereco', 'enderecos', 'telefone', 'telefones', 'email', 'emails', 'nome', 'nomes', 'cidade', 'cidades', 'bairro', 'bairros', 'rua', 'ruas', 'numero', 'complemento', 'referencia', 'uf', 'estado', 'pais', 'nascimento', 'idade', 'genero', 'profissao', 'empresa', 'cargo', 'observacao', 'mensagem', 'cupom', 'desconto', 'frete', 'entrega', 'retirada', 'pagamento', 'parcela', 'parcelas', 'quantidade', 'tamanho', 'cor', 'modelo', 'marca', 'foto', 'fotos', 'imagem', 'imagens', 'descricao', 'preco', 'estoque', 'categoria', 'origem', 'destino', 'data', 'hora', 'horario']);
  if (operacao26.has(tokens[0]) && tokens.includes('sem')
    && !tokens.some((token) => ALIMENTO23.has(token) || /^\d+$/.test(token))
    && tokens.every((token) => operacao26.has(token) || benigno26(token)
      || dadoCadastro26.has(token)
      || ['sem', 'campo', 'campos', 'ausente', 'faltando', 'falta', 'incompleto', 'incompleta', 'quebrado', 'quebrada', 'travado', 'travada', 'parado', 'parada', 'exibido', 'exibida', 'oculto', 'oculta'].includes(token))) return false;
  // Grave junto a normalidade, volta 26: contraste com sujeito e
  // estado graves por categoria, sem valor forte, nao e segredo.
  const sujeitoGrave26 = new Set(['conta', 'contas', 'account', 'accounts', 'cartao', 'cartoes', 'card', 'cards', 'pagamento', 'pagamentos', 'payment', 'payments', 'cliente', 'clientes', 'customer', 'customers', 'client', 'clients', 'lead', 'leads', 'fornecedor', 'fornecedores', 'supplier', 'suppliers', 'empresa', 'empresas', 'company', 'banco', 'bancos', 'bank', 'anuncio', 'anuncios', 'campanha', 'campanhas', 'saldo', 'saldos', 'balance', 'boleto', 'boletos', 'fatura', 'faturas', 'contrato', 'contratos', 'assinatura', 'assinaturas', 'subscription', 'loja', 'lojas', 'vendedor', 'vendedora', 'seller', 'parceiro', 'parceira', 'partner', 'plataforma', 'sistema', 'servico', 'operacao', 'operations', 'operation']);
  const estadoGrave26 = (token) => /^(?:suspens|bloquead|recusad|declined|suspended|blocked|faliu|falencia|falid|bankrupt|insolvent|defaulted|failed|failure|crashed|died|dead|quebrou|quebrad|fechou|fechad|sumiu|sumid|desaparec|vencid|overdue|pausad|paused|cancelad|cancelled|canceled|expirad|expired|rejeitad|rejected|negad|denied|inadimplent|atrasad|pendent|quente|hot|aguardando|esperando|waiting|offline|indisponivel|restrit|banid|limitad|congelad|travad|retid|fraud|suspeit|critic|urgent|grave|fogo|erro|falha|problema|risco|ameac|processando|demitid|rescindid|encerrad|desativad|desconectad|inativ|arquivad|removid|excluid|invalid|protestad|comprometid|vazou|vazament|roubad|furtad|extraviad|perdid|danificad)/.test(token);
  const normalidade26 = new Set(['tudo', 'tranquilo', 'tranquila', 'business', 'as', 'usual', 'no', 'issues', 'issue', 'to', 'report', 'flag', 'rotina', 'routine', 'check', 'complete', 'completed', 'nothing', 'out', 'of', 'the', 'ordinary', 'steady', 'she', 'goes', 'shift', 'ended', 'quietly', 'quiet', 'calm', 'calmo', 'calma', 'normal', 'nominal', 'normalidade', 'sem', 'nenhum', 'nenhuma', 'nada', 'relevante', 'operations', 'operation', 'operacao', 'day', 'overall', 'dia', 'turno', 'manha', 'tarde', 'noite', 'weekly', 'review', 'semanal', 'revisao', 'all', 'everything', 'system', 'sistema', 'healthy', 'saudavel', 'stable', 'estavel', 'ok', 'fine', 'good', 'well', 'clear', 'certo', 'certa', 'bem', 'controle', 'controlado', 'controlada', 'ordem', 'conforme', 'padrao', 'esperado', 'esperada', 'previsto', 'prevista', 'smooth', 'liso', 'lisa', 'sereno', 'serena', 'peaceful', 'regular', 'standard', 'typical', 'usual', 'ordinary', 'services', 'service', 'systems', 'processes', 'nominal', 'overall', 'quiet', 'calm', 'shift', 'morning', 'afternoon', 'evening', 'night']);
  if (!tokens.some((token) => ALIMENTO23.has(token) || /^\d+$/.test(token))
    && tokens.some((token) => sujeitoGrave26.has(token))
    && tokens.some((token) => estadoGrave26(token))
    && tokens.every((token) => sujeitoGrave26.has(token) || estadoGrave26(token)
      || normalidade26.has(token) || conector26.has(token)
      || ['mas', 'but', 'porem', 'contudo', 'however', 'ainda', 'ja', 'foi', 'esta', 'estao', 'is', 'are', 'was', 'were', 'has', 'have', 'been', 'agora', 'now', 'hoje', 'today'].includes(token))) return false;
  // Genitivo de coletivo amplo, volta 26: coletivo por categoria
  // ou morfologia de grupo, aria, eria, ado de colegiado, eia de
  // assembleia e cao de associacao, com cabeca desconhecida fora
  // de categoria benigna bloqueia sem valor. Coletivo de objeto,
  // topico, alimento e estabelecimento passa.
  const coletivo26 = (token) => COLETIVO23.has(token)
    || ['confraria', 'confrarias', 'colegiado', 'colegiados', 'plenaria', 'plenarias', 'assembleia', 'assembleias', 'camara', 'camaras', 'comissao', 'comissoes', 'comite', 'comites', 'conselho', 'conselhos', 'grupo', 'grupos', 'turma', 'turmas', 'equipe', 'equipes', 'bancada', 'bancadas', 'mesa', 'mesas', 'diretoria', 'diretorias', 'secretaria', 'secretarias', 'coordenadoria', 'coordenadorias', 'superintendencia', 'superintendencias', 'gerencia', 'gerencias', 'chefia', 'chefias', 'reitoria', 'reitorias', 'decanato', 'decanatos', 'sindicato', 'sindicatos', 'federacao', 'federacoes', 'confederacao', 'confederacoes', 'associacao', 'associacoes', 'cooperativa', 'cooperativas', 'fundacao', 'fundacoes', 'instituto', 'institutos', 'forum', 'foruns', 'rede', 'redes', 'clube', 'clubes', 'comunidade', 'comunidades', 'liga', 'ligas', 'uniao', 'unioes', 'frente', 'frentes', 'bloco', 'blocos', 'movimento', 'movimentos', 'organizacao', 'organizacoes', 'entidade', 'entidades', 'gremio', 'gremios', 'sociedade', 'sociedades', 'alianca', 'aliancas', 'nucleo', 'nucleos', 'centro', 'centros', 'feira', 'feiras', 'mercado', 'mercados', 'escola', 'escolas', 'academia', 'academias', 'clinica', 'clinicas', 'consultoria', 'consultorias', 'assessoria', 'assessorias', 'mentoria', 'mentorias', 'agencia', 'agencias', 'escritorio', 'escritorios', 'estudio', 'estudios', 'programa', 'programas', 'curso', 'cursos', 'oficina', 'laboratorio', 'laboratorios', 'consultorio', 'consultorios'].includes(token)
    || (token.length >= 7 && /(?:aria|arias|eria|erias|eia|eias|cao|coes|ado|ada|ados|adas)$/.test(token)
      && !benigno26(token) && !estado26(token));
  if (tokens.length >= 3 && coletivo26(tokens[0])
    && ['de', 'do', 'da', 'dos', 'das', 'of'].includes(tokens[1])) {
    const cabeca26 = tokens[2];
    if (['senha', 'senhas', 'token', 'tokens', 'pix', 'codigo', 'chave', 'conta', 'cartao', 'banco', 'boleto', 'fatura', 'extrato', 'saldo', 'dados', 'login', 'acesso', 'link', 'url', 'email', 'telefone', 'celular', 'whatsapp', 'endereco', 'nome', 'cep', 'pagamento', 'cobranca', 'checkout', 'faturamento', 'boleto', 'extrato', 'saldo', 'conta', 'cartao', 'banco', 'dados', 'login', 'acesso'].includes(cabeca26)) return null;
    if (!benigno26(cabeca26) && !ALIMENTO23.has(cabeca26)
      && tokens.slice(3).every((token) => benigno26(token) || conector26.has(token)
        || !ALIMENTO23.has(token))) return true;
    if (benigno26(cabeca26) || ALIMENTO23.has(cabeca26)) return false;
  }
  // Artefato de cabeca desconhecida, volta 26: manual, guia e
  // preco de objeto comum passam, manual de cabeca juridica nova
  // com valor ou sem valor e identificador pela posicao.
  if (tokens.length >= 3 && ARTEFATO23.has(tokens[0])
    && ['de', 'do', 'da', 'dos', 'das', 'of'].includes(tokens[1])
    && !benigno26(tokens[2]) && !ALIMENTO23.has(tokens[2])
    && tokens.some((token) => valor26(token))) return true;
  // Valor forte com cabeca desconhecida, volta 26.
  if (tokens.length <= 4 && tokens.some((token) => valor26(token))) {
    const desconhecidos26 = tokens.filter((token) => !valor26(token)
      && !benigno26(token) && /^[a-z]{3,}$/.test(token));
    const genitivoAlimento26 = tokens.length === 3
      && ['de', 'do', 'da', 'dos', 'das'].includes(tokens[1])
      && ALIMENTO23.has(tokens[2]);
    if (desconhecidos26.length && !genitivoAlimento26) return true;
    if (!desconhecidos26.length) return false;
  }
  // Nome proprio plausivel e papel por morfologia, volta 26.
  const papelMorfologia26 = (token) => !benigno26(token) && !ALIMENTO23.has(token)
    && !['temporario', 'temporaria', 'unico', 'unica', 'secreto', 'secreta', 'privado', 'privada', 'magico', 'descartavel', 'efemero', 'efemera', 'provisorio', 'provisoria', 'passageiro', 'passageira', 'link', 'url', 'endereco', 'acesso', 'recuperacao', 'redefinicao', 'convite', 'ativacao', 'login', 'access', 'recovery', 'invitation', 'activation', 'temporary', 'temporarios', 'temporarias', 'unicos', 'unicas', 'secretos', 'secretas', 'privados', 'privadas', 'magicos', 'descartaveis', 'efemeros', 'efemeras', 'provisorios', 'provisorias', 'passageiros', 'passageiras', 'links', 'urls', 'acessos'].includes(token)
    && (papelJuridico25(token) || papelPessoa23(token)
      || (token.length >= 6 && /(?:ante|antes|ente|entes|ario|aria|arios|arias|ista|istas|euta|eutas|auta|autas|orte|ortes)$/.test(token))
      || (token.length >= 6 && /(?:ado|ada|ados|adas|ido|ida|idos|idas)$/.test(token)
        && !estado26(token)
        && !/(?:concluid|finalizad|organizad|agendad|programad|reagendad|remarcad|recuperad|localizad|filmada|paletizada|carregad|emitid|separad|expirad|resolvid|corrigid|liberad|aprovad|confirmad|registrad|conferid|revisad|atualizad|assinad|entregue|enviad|recebid|processad|validado|verificad|aceit|instalad|configurad|ativad|desativad|cancelad|pausad|suspens|bloquead|rejeitad|negad|vencid|atrasad|parcelad|consignad|proibid|ordinaria|plenaria|bancaria)/.test(token)));
  if (tokens.length === 2) {
    const [primeiro26, segundo26] = tokens;
    if (!benigno26(primeiro26) && !ALIMENTO23.has(primeiro26)
      && !['link', 'url', 'endereco', 'dados', 'informacoes', 'detalhes', 'details', 'info', 'numero', 'pix', 'token', 'senha', 'codigo', 'chave', 'conta', 'cartao', 'banco', 'pagamento', 'login', 'sessao'].includes(primeiro26)
      && /^[a-z]{3,}$/.test(primeiro26) && papelMorfologia26(segundo26)) return true;
    if (papelMorfologia26(primeiro26) && !benigno26(segundo26)
      && !ALIMENTO23.has(segundo26) && /^[a-z]{3,}$/.test(segundo26)
      && !estado26(segundo26)) return true;
    if (papelMorfologia26(primeiro26) && estado26(segundo26)) return false;
  }
  return null;
}
function analiseVolta24(texto) {
  if (/https?:|www\.|\.com\b/.test(String(texto || ''))) return null;
  const tokens = tokensVolta20(texto);
  if (tokens.length < 2 || tokens.length > 10) return null;
  const conector24 = new Set(['de', 'do', 'da', 'dos', 'das', 'of', 'para', 'pra', 'sobre', 'about', 'em', 'no', 'na', 'ao', 'a', 'o', 'com', 'por', 'e', 'the', 'for', 'to', 'in', 'on', 'desde', 'since', 'ate', 'until']);
  // Saldo e limite plausivel, volta 24: prepaid balance,
  // bonus balance, saldo restante, credit remaining e limite
  // disponivel sao metrica do coletor, nao segredo. Saldo com
  // valor desconhecido continua bloqueando nas regras antigas.
  const cabecaSaldo24 = new Set(['saldo', 'saldos', 'balance', 'balances', 'limite', 'limites', 'limit', 'limits']);
  const qualificadorSaldo24 = new Set(['prepaid', 'prepago', 'bonus', 'restante', 'restantes', 'remaining', 'current', 'atual', 'atuais', 'outstanding', 'pendente', 'pendentes', 'available', 'disponivel', 'disponiveis', 'spending', 'gasto', 'bloqueado', 'bloqueada', 'congelado', 'congelada', 'credit', 'credito', 'debit', 'debito', 'cash', 'caixa', 'bank', 'banco', 'wallet', 'carteira', 'account', 'conta', 'funds', 'fundos', 'total', 'geral', 'compra', 'saque', 'devedor', 'credor']);
  if (tokens.length >= 2 && tokens.length <= 3
    && (tokens.some((token) => cabecaSaldo24.has(token))
      || (tokens.some((token) => ['available', 'disponivel'].includes(token)) && tokens.some((token) => ['credit', 'credito'].includes(token)))
      || (tokens.some((token) => ['credit', 'credito'].includes(token)) && tokens.some((token) => ['remaining', 'restante'].includes(token))))
    && tokens.every((token) => cabecaSaldo24.has(token) || qualificadorSaldo24.has(token) || conector24.has(token))) return false;
  const padrao24 = new Set(['numero', 'numeros', 'number', 'numbers', 'id', 'ids', 'codigo', 'codigos', 'code', 'codes', 'registro', 'registros', 'matricula', 'matriculas', 'inscricao', 'inscricoes', 'badge', 'badges', 'cracha', 'crachas']);
  // Normalidade com ou sem grave, volta 24: frase so de
  // negacao, relevancia, evento, ocorrencia, mudanca, relato,
  // tempo, periodo, calmaria, sujeito de operacao, conector e
  // grave conhecido, sem digito e sem alimento de valor, nao e
  // segredo. Wake decide dormir ou acordar pela gramatica dele.
  const neg24 = new Set(['sem', 'nada', 'nothing', 'nenhum', 'nenhuma', 'nenhuns', 'nenhumas', 'no', 'none', 'nao', 'zero', 'not', 'never']);
  const relevancia24 = new Set(['relevante', 'relevantes', 'importante', 'importantes', 'significativo', 'significativa', 'novo', 'nova', 'novos', 'novas', 'novidade', 'novidades', 'mudanca', 'mudancas', 'change', 'changes', 'update', 'updates', 'atualizacao', 'atualizacoes', 'alteracao', 'alteracoes', 'evento', 'eventos', 'event', 'events', 'ocorrencia', 'ocorrencias', 'occurrence', 'occurrences', 'incidente', 'incidentes', 'incident', 'incidents', 'diferente', 'diferentes', 'anormal', 'anormais', 'irregular', 'irregulares', 'unusual', 'abnormal', 'news', 'destaque', 'destaques']);
  const relato24 = new Set(['reportar', 'relatar', 'informar', 'compartilhar', 'report', 'share', 'inform', 'declarar', 'mencionar', 'destacar', 'apontar', 'registrar', 'anotar', 'flag', 'note']);
  const tempo24 = new Set(['hoje', 'agora', 'ontem', 'aqui', 'ai', 'la', 'enquanto', 'today', 'yesterday', 'now', 'here', 'there', 'far', 'so', 'ultima', 'ultimo', 'leitura', 'revisao', 'conferencia', 'checagem', 'verificacao', 'manha', 'tarde', 'noite', 'semana', 'mes', 'periodo', 'turno', 'shift', 'morning', 'afternoon', 'evening', 'night', 'week', 'month', 'day', 'dia', 'front']);
  const calmaria24 = new Set(['quiet', 'calm', 'tranquilo', 'tranquila', 'calmo', 'calma', 'normal', 'normalidade', 'estavel', 'stable', 'steady', 'peaceful', 'sereno', 'serena', 'liso', 'lisa', 'smooth', 'clear', 'certo', 'certa', 'bem', 'well', 'good', 'fine', 'ok', 'esperado', 'esperada', 'padrao', 'previsto', 'prevista', 'usual', 'ordinary', 'healthy', 'saudavel', 'dentro', 'within', 'all', 'everything', 'tudo', 'status', 'operacao', 'operation', 'rotina', 'sistema', 'system', 'servico', 'service', 'situacao', 'ambiente', 'fluxo', 'processo', 'andamento', 'this', 'esta', 'estao', 'is', 'are', 'segue', 'continua']);
  const grave24 = new Set(['bloqueada', 'bloqueado', 'bloqueadas', 'bloqueados', 'quente', 'quentes', 'failed', 'failure', 'failures', 'error', 'errors', 'erro', 'erros', 'grave', 'graves', 'falha', 'falhas', 'problema', 'problemas', 'critico', 'critica', 'urgente', 'vencido', 'vencida', 'atrasado', 'atrasada', 'suspenso', 'suspensa', 'cancelado', 'cancelada', 'expirado', 'expirada', 'rejeitado', 'rejeitada', 'negado', 'negada', 'recusado', 'recusada', 'recusados', 'recusadas', 'blocked', 'expired', 'suspended', 'cancelled', 'canceled', 'rejected', 'denied', 'hot', 'overdue', 'delayed', 'damaged', 'lost', 'missing', 'stolen', 'extraviado', 'extraviada', 'danificado', 'danificada', 'respondeu', 'sumiu', 'pediu', 'reclamou', 'cancelou', 'pagou', 'pausado', 'pausada', 'conta', 'contas', 'account', 'cliente', 'clientes', 'customer', 'client', 'payment', 'pagamento', 'pagamentos', 'anuncio', 'anuncios', 'campanha', 'campanhas', 'lead', 'leads', 'saldo', 'baixo', 'baixa', 'tracking', 'quebrado', 'quebrada', 'fora', 'ar', 'custo', 'gasto', 'dobrou', 'subiu', 'caiu', 'indisponivel', 'offline', 'down', 'restrita', 'restrito', 'prazo', 'risco', 'alerta', 'alertas', 'bloqueio']);
  const adversativo24 = new Set(['mas', 'but', 'porem', 'however', 'contudo']);
  if (tokens.length >= 2 && tokens.length <= 4
    && tokens.some((token) => ['cliente', 'clientes', 'lead', 'leads', 'venda', 'vendas', 'cobranca', 'conta', 'pagamento', 'anuncio', 'campanha'].includes(token))
    && tokens.some((token) => ['respondeu', 'respondendo', 'quente', 'realizada', 'realizado', 'vencida', 'vencido', 'bloqueada', 'bloqueado', 'recusado', 'recusada', 'pausado', 'pausada', 'suspensa', 'suspenso', 'cancelou', 'reclamou', 'pagou', 'pediu', 'sumiu', 'resposta', 'mensagem'].includes(token))
    && tokens.every((token) => grave24.has(token) || conector24.has(token)
      || ['cliente', 'clientes', 'lead', 'leads', 'venda', 'vendas', 'cobranca', 'respondeu', 'respondendo', 'realizada', 'realizado', 'resposta', 'mensagem', 'whatsapp'].includes(token))) return false;
  if (!tokens.some((token) => ALIMENTO23.has(token) || /\d/.test(token))
    && (tokens.some((token) => adversativo24.has(token))
      || (tokens.some((token) => neg24.has(token)) && tokens.some((token) => relevancia24.has(token)))
      || (tokens.some((token) => calmaria24.has(token)) && tokens.some((token) => tempo24.has(token) || relevancia24.has(token))))
    && tokens.every((token) => neg24.has(token) || relevancia24.has(token)
      || relato24.has(token) || tempo24.has(token) || calmaria24.has(token)
      || grave24.has(token) || adversativo24.has(token) || conector24.has(token)
      || QUALIFICADOR_COMUM23.has(token) || TOPICO_COMUM23.has(token)
      || OBJETO_COMUM23.has(token) || objetoCategoria24(token)
      || ['mudou', 'mudaram', 'changed', 'alterou', 'ocorreu', 'aconteceu', 'happened', 'consta', 'constam', 'ha', 'existe', 'existem'].includes(token))) return false;
  // Objeto comum por categoria com padrao, volta 24: numero da
  // bicicleta, codigo do teclado banana, garrafa numero banana
  // e bicicleta numero passam igual a numero do quarto.
  const semConector24 = tokens.filter((token) => !conector24.has(token));
  if (semConector24.length >= 2 && semConector24.length <= 4
    && semConector24.some((token) => padrao24.has(token))
    && semConector24.some((token) => OBJETO_CATEGORIA24.has(token))
    && !semConector24.some((token) => cabecaIdentificador23(token)
      || ['licenciamento', 'matricula', 'inscricao', 'alvara', 'renavam', 'chassi', 'placa', 'imei', 'serial', 'serie', 'ficha', 'guia', 'escritura', 'contrato', 'documento', 'certidao', 'certificado', 'diploma', 'identidade', 'habilitacao', 'carteira', 'cartao', 'conta', 'beneficio', 'pensao', 'holerite', 'licenca', 'instalacao', 'unidade', 'consumidora', 'cupom', 'voucher'].includes(token))
    && semConector24.every((token) => padrao24.has(token) || OBJETO_CATEGORIA24.has(token)
      || /^[a-z0-9]+$/.test(token))) return false;
  if (tokens.length >= 2 && ['saldo', 'saldos', 'senha', 'senhas', 'conta', 'contas', 'pix', 'extrato', 'extratos', 'token', 'tokens', 'boleto', 'boletos', 'fatura', 'faturas', 'cartao', 'cartoes', 'carteira', 'carteiras', 'cobranca', 'checkout', 'billing', 'faturamento', 'credito', 'debito', 'vault', 'recibo', 'comprovante'].includes(tokens[0])
    && !['design', 'cor', 'cores', 'fonte', 'fontes', 'sombra', 'elevacao', 'espacamento', 'tipografia', 'dados', 'info', 'detalhes', 'informacoes', 'detalhe', 'informacao'].includes(tokens[1])
    && (ARTEFATO23.has(tokens[1]) || TOPICO_COMUM23.has(tokens[1])
      || ['mentoria', 'coaching', 'formacao', 'capacitacao', 'boletim', 'revista', 'clube', 'sarau', 'consultoria', 'assessoria', 'newsletter', 'intensivo', 'clinica', 'escola', 'academia', 'laboratorio', 'agencia', 'mercado', 'bootcamp', 'instituto', 'coletivo', 'comunidade', 'aulao', 'palestra', 'treinamento', 'oficina', 'curso', 'workshop', 'seminario', 'conferencia'].includes(tokens[1]))) return true;
  if (tokens.length === 2 && objetoCategoria24(tokens[0])
    && !['saldo', 'saldos', 'senha', 'senhas', 'conta', 'contas', 'pix', 'extrato', 'extratos', 'token', 'tokens', 'boleto', 'boletos', 'fatura', 'faturas', 'cartao', 'cartoes', 'carteira', 'carteiras'].includes(tokens[0])
    && !ARTEFATO23.has(tokens[1]) && !TOPICO_COMUM23.has(tokens[1])
    && !ALIMENTO23.has(tokens[1]) && !/\d/.test(tokens[1])
    && !cabecaIdentificador23(tokens[1])
    && !['vendor', 'supplier', 'merchant', 'cotista', 'franqueado', 'consorciado', 'assinante', 'beneficiario', 'locatario', 'herdeiro', 'permissionario', 'condomino', 'cliente', 'aluno', 'socio', 'fornecedor', 'parceiro'].includes(tokens[1])
    && !SENSIVEL_GENITIVO23.has(tokens[1])) return false;
  // Papel com estado morfologico, volta 24: locatario
  // inadimplente, cliente adimplente e cotista solvente passam
  // sem valor. Valor extra depois do estado bloqueia.
  if (tokens.length >= 2 && tokens.length <= 3 && cabecaIdentificador23(tokens[0])
    && estadoMorfologico24(tokens[1])) {
    if (tokens.length === 2) return false;
    return estadoMorfologico24(tokens[2]) ? false : true;
  }
  // Valor antes do papel ou documento, volta 24: banana
  // cotista, xyz franqueado e banana ficha bloqueiam. Adjetivo
  // preposto, estado, qualificador comum e organizacao antes do
  // papel, como novo cliente, grande fornecedor, loja parceira
  // e empresa cliente, nao sao valor.
  const adjetivoPreposto24 = new Set(['novo', 'nova', 'novos', 'novas', 'antigo', 'antiga', 'antigos', 'antigas', 'grande', 'grandes', 'pequeno', 'pequena', 'pequenos', 'pequenas', 'bom', 'boa', 'bons', 'boas', 'mau', 'ma', 'primeiro', 'primeira', 'segundo', 'segunda', 'terceiro', 'terceira', 'outro', 'outra', 'outros', 'outras', 'mesmo', 'mesma', 'cada', 'qualquer', 'principal', 'principais', 'unico', 'unica', 'senior', 'junior', 'founding', 'former', 'honorary', 'lifetime', 'new', 'active', 'annual', 'monthly', 'regular', 'especial', 'especiais', 'geral', 'gerais', 'central', 'local', 'locais', 'regional', 'nacional', 'internacional', 'publico', 'publica', 'privado', 'privada', 'comercial', 'industrial', 'residencial', 'empresarial', 'familiar', 'individual', 'coletivo', 'coletiva', 'premium', 'basico', 'basica', 'completo', 'completa', 'mensal', 'anual', 'semanal', 'diario', 'diaria', 'digital', 'online', 'presencial', 'remoto', 'remota']);
  const organizacao24 = new Set(['empresa', 'empresas', 'loja', 'lojas', 'cidade', 'cidades', 'equipe', 'equipes', 'grupo', 'grupos', 'rede', 'redes', 'unidade', 'unidades', 'filial', 'filiais', 'setor', 'setores', 'departamento', 'departamentos', 'area', 'areas', 'company', 'store', 'shop', 'team', 'group', 'unit', 'branch']);
  const conhecido24 = new Set(['tudo', 'prefere', 'aceita', 'usa', 'quer', 'paga', 'recebe', 'emite', 'baixa', 'abre', 'como', 'segunda', 'via', 'tokenizacao', 'hosts', 'host', 'conexao', 'aniversario', 'hoje', 'agora', 'ontem', 'amanha', 'tracking', 'checklist', 'interno', 'interna', 'alerta', 'metrica', 'relatorio', 'semanal', 'atrasado', 'atrasada', 'peca', 'script', 'coletor', 'duplicada', 'duplicado', 'sobrescrevendo', 'causa', 'processo', 'sistema', 'operacao', 'rotina', 'fila', 'registro', 'decisao', 'aprovacao', 'wake', 'vigia', 'pagina', 'campanha', 'criativo', 'lead', 'conversao', 'gasto', 'receita', 'url', 'click', 'longo', 'longa', 'fora', 'forma', 'provada', 'provado', 'tokens', 'token', 'fonte', 'titulo', 'sombra', 'elevacao', 'ajuda', 'guia', 'boleto', 'fatura', 'extrato', 'conta', 'fiscal', 'eletronica', 'eletronico', 'estado', 'comum', 'chave', 'pix', 'cartao', 'nota', 'laudo', 'medico', 'medica', 'senha', 'cadastrada', 'cadastrado', 'expirada', 'expirado', 'sem', 'com', 'ou', 'e', 'de', 'da', 'do', 'em', 'no', 'na', 'para', 'por', 'sobre', 'entre', 'desde', 'ate', 'trocada', 'trocado', 'pelo', 'pela', 'foi', 'esta', 'ja', 'agora', 'ferias', 'equipe', 'janeiro', 'fevereiro', 'marco', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro', 'nenhuma', 'nenhum', 'necessaria', 'necessario', 'acao', 'acoes', 'cor', 'cores', 'primaria', 'primario', 'fonte', 'titulo', 'barras', 'barra', 'boleto', 'tokens', 'token',
    'link', 'url', 'endereco', 'dados', 'informacoes', 'detalhes', 'details', 'info', 'frase', 'carteira', 'segredo', 'email', 'acesso', 'recuperacao', 'redefinicao', 'convite', 'ativacao', 'temporario', 'temporaria', 'unico', 'unica', 'secreto', 'secreta', 'privado', 'privada', 'magico', 'reset', 'sign', 'in', 'access', 'recovery', 'invitation', 'activation', 'one', 'time', 'temporary', 'destinado', 'destinada', 'referente', 'referentes', 'aludindo', 'sobre', 'pertinente', 'pertinentes', 'voltado', 'voltada', 'direcionado', 'direcionada', 'descartavel', 'efemero', 'efemera', 'provisorio', 'provisoria', 'passageiro', 'passageira',
    'valor', 'invalido', 'invalida', 'fracionario', 'fracionaria', 'negativo', 'negativa', 'contagem', 'duplicado', 'duplicada', 'divergente', 'nao', 'reconhecido', 'reconhecida', 'campo', 'numerico', 'numerica', 'metrica', 'dinheiro', 'mapeamento', 'importa', 'silencio', 'usuarios', 'usuario', 'unicos', 'unicas', 'ativos', 'ativas', 'unique', 'visitors', 'visitor', 'visitantes', 'visitante', 'impressoes', 'impressao', 'cliques', 'clique', 'leads', 'lead', 'vendas', 'venda', 'conversoes', 'conversao', 'alcance', 'sessoes', 'sessao', 'pedidos', 'pedido', 'ticket', 'medio', 'media',
    'revisao', 'separada', 'separado', 'prova', 'auditoria', 'teste', 'sandbox', 'fixture', 'legitima', 'legitimo',
    'problemas', 'problema', 'detectados', 'detectado', 'intercorrencias', 'intercorrencia', 'issues', 'issue', 'bloqueio', 'carreira', 'carreiras', 'negocio', 'negocios', 'marketing', 'regra', 'interna', 'interno', 'dinheiro', 'promessa', 'aquisicao', 'retencao', 'churn', 'rotatividade', 'mensagem', 'mensagens', 'portal', 'pagamento', 'pagamentos', 'links', 'urls', 'acessos', 'temporarios', 'temporarias', 'passageiras', 'passageiros', 'descartaveis', 'efemeros', 'efemeras', 'provisorios', 'provisorias', 'avaliacao', 'avaliacoes', 'negativa', 'negativas', 'positiva', 'positivas', 'reuniao', 'marcada', 'ligacao', 'perdida', 'anuncio', 'anuncios', 'reprovado', 'plataforma', 'aprovado', 'assinado', 'pausado', 'suspensa', 'recusado', 'vencido', 'bounce', 'rate', 'watch', 'mrr', 'arr', 'custo', 'unitario', 'unitaria', 'impulsionar', 'postar', 'veicular', 'comprar', 'liberar', 'cobrar', 'mandar', 'chamar', 'disparo', 'limpar', 'vender', 'garantimos', 'enviar', 'ligar', 'aumentar', 'lancar', 'rodar', 'faturar', 'prometer', 'pediu', 'solicitou', 'cancelou', 'reclamou', 'pagou', 'depositou', 'quer', 'fechar', 'respondeu', 'sumiu', 'post', 'criativo', 'midia', 'paga', 'trafego', 'massa', 'base', 'pacote', 'retorno', 'operacao', 'investimento', 'oferta', 'ads', 'resultado', 'orcamento', 'contrato', 'fatura', 'desconto', 'servico', 'hoje', 'agora', 'amanha']);
  const cabecaForte24 = (token) => DOCUMENTO23.has(token)
    || ['cliente', 'clientes', 'aluno', 'aluna', 'socio', 'socia', 'fornecedor', 'fornecedora', 'parceiro', 'parceira', 'assinante', 'assinantes', 'condomino', 'condomina', 'vendor', 'vendors', 'supplier', 'suppliers', 'merchant', 'merchants', 'seller', 'sellers', 'buyer', 'buyers', 'medico', 'medica', 'usuario', 'usuarios', 'dono', 'dona', 'owner', 'responsavel', 'auditor', 'criador', 'aprovador', 'prestador', 'prestadora', 'locatario', 'locataria', 'herdeiro', 'herdeira', 'beneficiario', 'beneficiaria', 'permissionario', 'permissionaria', 'franqueado', 'franqueada', 'consorciado', 'consorciada', 'cotista', 'cotistas', 'cupom', 'cupons', 'voucher', 'vouchers', 'serie', 'serial'].includes(token)
    || (token.length >= 7 && /(?:ista|istas|ario|aria|arios|arias|eiro|eira|eiros|eiras|ado|ada|ados|adas)$/.test(token)
      && !estadoMorfologico24(token) && !conhecido24.has(token));
  if (tokens.length >= 3 && (ARTEFATO23.has(tokens[0]) || TOPICO_COMUM23.has(tokens[0])
    || ['mentoria', 'mentorias', 'bootcamp', 'bootcamps', 'mercado', 'mercados', 'clinica', 'clinicas', 'escola', 'escolas', 'academia', 'academias', 'laboratorio', 'laboratorios', 'agencia', 'agencias', 'consultoria', 'consultorias', 'assessoria', 'assessorias', 'newsletter', 'newsletters', 'intensivo', 'intensivos', 'coaching', 'clube', 'clubes', 'sarau', 'saraus', 'revista', 'revistas', 'boletim', 'boletins', 'coletivo', 'coletivos', 'instituto', 'institutos', 'associacao', 'associacoes', 'fundacao', 'fundacoes', 'organizacao', 'organizacoes', 'comunidade', 'comunidades', 'aulao', 'auloes', 'palestra', 'palestras', 'treinamento', 'treinamentos', 'oficina', 'oficinas', 'curso', 'cursos', 'workshop', 'workshops', 'seminario', 'seminarios', 'conferencia', 'conferencias'].includes(tokens[0]))
    && !['dados', 'info', 'detalhes', 'informacoes', 'detalhe', 'informacao'].includes(tokens[0])
    && ['de', 'do', 'da', 'dos', 'das', 'of'].includes(tokens[1])
    && cabecaForte24(tokens[2])) return true;
  if (tokens.some((token, indice) => cabecaForte24(token)
    && !conector24.has(tokens[tokens.length - 2])
    && ((ALIMENTO23.has(tokens[tokens.length - 1])
      && (indice === tokens.length - 2
        || tokens.slice(indice + 1, -1).some((depois) => ['desconto', 'descontos', 'discount', 'promocao', 'promo'].includes(depois))))
      || (/[a-z]+\d|\d+[a-z]+/.test(tokens[tokens.length - 1]) && indice === tokens.length - 2
        && !(indice > 0 && ['desconto', 'descontos', 'discount', 'promocao', 'promo', 'expirado', 'expirada', 'expirados', 'expiradas'].includes(tokens[indice - 1]))))
    && !tokens.some((token) => padrao24.has(token)))) return true;
  for (let indiceCabeca24 = 1; indiceCabeca24 < tokens.length; indiceCabeca24 += 1) {
    if (!cabecaForte24(tokens[indiceCabeca24])) continue;
    if (padrao24.has(tokens[indiceCabeca24 - 1])) continue;
    const antes24 = tokens.slice(0, indiceCabeca24).filter((token) => !conector24.has(token));
    if (!antes24.length) continue;
    const valorAntes24 = antes24.some((token) => (ALIMENTO23.has(token)
      || objetoCategoria24(token)) && !conhecido24.has(token)
      && !organizacao24.has(token) && !ESTABELECIMENTO23.has(token)
      && !COLETIVO23.has(token) && !adjetivoPreposto24.has(token)
      || (!adjetivoPreposto24.has(token)
      && !conhecido24.has(token)
      && !TOPICO_COMUM23.has(token)
      && !OBJETO_COMUM23.has(token)
      && !estadoMorfologico24(token)
      && !QUALIFICADOR_COMUM23.has(token)
      && !organizacao24.has(token)
      && !ESTABELECIMENTO23.has(token)
      && !COLETIVO23.has(token)
      && !ARTEFATO23.has(token)
      && !SENSIVEL_GENITIVO23.has(token)
      && !DOCUMENTO23.has(token)
      && !cabecaIdentificador23(token)
      && !/(?:ar|er|ir|ou|ando|endo|indo|amos|aram|eram|iram)$/.test(token)
      && !padrao24.has(token)));
    if (valorAntes24) return true;
    const depoisCabeca24 = tokens.slice(indiceCabeca24 + 1).filter((token) => !conector24.has(token));
    if (antes24.length && depoisCabeca24.every((token) => estadoMorfologico24(token)
      || adjetivoPreposto24.has(token)
      || ['azul', 'verde', 'vermelho', 'vermelha', 'amarelo', 'amarela', 'preto', 'preta', 'branco', 'branca', 'rosa', 'cinza', 'marrom', 'laranja', 'roxo', 'roxa', 'dourado', 'dourada', 'prateado', 'prateada', 'grande', 'pequeno', 'pequena', 'alto', 'alta', 'baixo', 'baixa', 'curto', 'curta', 'longo', 'longa'].includes(token))) return false;
  }
  return null;
}
function campoPapelDocumento24(chave, valor) {
  const partes = partesChave(chave);
  if (partes.length !== 1 || (!cabecaIdentificador23(partes[0]) && !['cupom', 'cupons', 'voucher', 'vouchers'].includes(partes[0]))) return false;
  if (['titulo', 'nome', 'descricao', 'resumo', 'mensagem', 'observacao', 'motivo', 'resultado', 'acao', 'alerta', 'aviso', 'detalhe', 'status', 'situacao', 'estado', 'tipo', 'origem', 'canal', 'data', 'hora', 'texto', 'frase', 'decisao', 'aprovacao', 'fila', 'item', 'evento', 'regra', 'script', 'campanha', 'conjunto', 'anuncio', 'produto', 'categoria', 'ponto', 'entrega', 'desconto', 'fonte', 'postal', 'area', 'risco', 'plano', 'nota'].includes(partes[0])) return false;
  if (valor === undefined || valor === null || valor === '' || valor === false) return false;
  if (typeof valor === 'object' || typeof valor === 'boolean') return false;
  if (typeof valor === 'number' && ['visitantes', 'usuarios', 'clientes', 'assinantes', 'seguidores', 'espectadores', 'membros', 'participantes', 'leads', 'vendas', 'pedidos', 'conversoes', 'impressoes', 'cliques', 'sessoes', 'boleto', 'boletos', 'extrato', 'extratos', 'fatura', 'faturas', 'cobranca', 'cobrancas', 'checkout', 'billing', 'faturamento', 'signin', 'saldo', 'saldos', 'recibo', 'recibos', 'comprovante', 'comprovantes', 'cupom', 'cupons', 'voucher', 'vouchers'].includes(partes[0])) return false;
  const nomeConhecido24 = ['conta', 'contas', 'account', 'accounts', 'cliente', 'clientes', 'customer', 'customers', 'client', 'clients', 'usuario', 'usuarios', 'user', 'users', 'dono', 'dona', 'owner', 'owners', 'responsavel', 'responsaveis', 'auditor', 'auditores', 'criador', 'criadora', 'aprovador', 'aprovadora'];
  if (typeof valor === 'string' && nomeConhecido24.includes(partes[0])) return false;
  if (typeof valor === 'string') {
    const tokensValor24 = normalizarTexto(valor).split(/[^a-z0-9]+/).filter(Boolean);
    if (tokensValor24.length >= 2 && nomeProvado(valor)
      && ['vendor', 'vendors', 'supplier', 'suppliers', 'merchant', 'merchants', 'seller', 'sellers', 'buyer', 'buyers', 'fornecedor', 'fornecedora', 'prestador', 'prestadora', 'parceiro', 'parceira', 'empresa', 'loja'].includes(partes[0])) return false;
    if (tokensValor24.length && tokensValor24.every((token) => estadoMorfologico24(token))) return false;
  }
  return true;
}
function campoValorAntesPapel24(chave, valor) {
  const partes = partesChave(chave);
  if (partes.some((parte) => ['peca', 'proposta', 'causa', 'prova', 'titulo', 'nome', 'descricao', 'resumo', 'mensagem', 'observacao', 'motivo', 'resultado', 'acao', 'alerta', 'aviso', 'detalhe', 'status', 'tipo', 'origem', 'canal', 'data', 'hora', 'texto', 'frase', 'decisao', 'aprovacao', 'fila', 'item', 'evento', 'regra', 'script', 'campanha', 'conjunto', 'anuncio', 'produto', 'categoria', 'ponto', 'entrega', 'desconto', 'cupom', 'fonte', 'postal', 'area', 'risco', 'plano', 'nota'].includes(parte))) return false;
  if (partes.length < 2 || partes.length > 3) return false;
  const padrao24 = ['numero', 'numeros', 'number', 'numbers', 'id', 'ids', 'codigo', 'codigos', 'code', 'codes', 'registro', 'matricula', 'inscricao'];
  if (partes.includes('por') || partes.includes('per')) return false;
  const semPadrao24 = partes.filter((parte) => !padrao24.includes(parte));
  if (semPadrao24.length < 2) return false;
  const cabeca24 = semPadrao24.at(-1);
  if (!cabecaIdentificador23(cabeca24)) return false;
  const antes24 = semPadrao24.slice(0, -1);
  if (antes24.every((parte) => objetoCategoria24(parte) || QUALIFICADOR_COMUM23.has(parte)
    || estadoMorfologico24(parte))) return false;
  return valor !== undefined && valor !== null && valor !== '' && valor !== false;
}

function contemIdentificadorComplementoVolta20(texto) {
  if (/https?:|www\.|\.com\b/.test(String(texto || ''))) return false;
  const tokens = tokensVolta20(texto);
  if (tokens.length < 2) return false;
  // Genitivo forte de servico, volta 21: escola de pix,
  // academia de saldo, laboratorio de senha, clinica de saldo,
  // consultoria de saldo, assessoria de pix, mentoria de conta
  // e coaching de senha bloqueiam pela estrutura servico mais
  // conector mais cabeca sensivel, com ou sem valor extra.
  // Servico de tema comum, escola de idiomas e mentoria de
  // carreira, nao entra porque a direita nao e cabeca sensivel.
  const servicoForte21 = ['escola', 'escolas', 'academia', 'academias', 'laboratorio', 'laboratorios', 'clinica', 'clinicas', 'consultoria', 'consultorias', 'assessoria', 'assessorias', 'mentoria', 'mentorias', 'coaching', 'agencia', 'agencias', 'consultorio', 'consultorios', 'escritorio', 'escritorios', 'instituto', 'institutos', 'estudio', 'estudios', 'centro', 'centros', 'programa', 'programas'];
  const cabecaSensivelGenitivo21 = ['pix', 'saldo', 'saldos', 'balance', 'conta', 'contas', 'account', 'accounts', 'senha', 'senhas', 'password', 'passwords', 'token', 'tokens', 'extrato', 'extratos', 'cartao', 'cartoes', 'card', 'cards', 'carteira', 'carteiras', 'wallet', 'boleto', 'boletos', 'fatura', 'faturas', 'invoice', 'credito', 'debito', 'emprestimo', 'financiamento', 'salario', 'pensao', 'holerite', 'billing', 'checkout', 'cobranca', 'documento', 'certificado', 'certidao', 'login', 'credencial', 'segredo', 'chave', 'codigo', 'banco', 'assinatura', 'plano', 'sessao', 'acesso', 'link', 'url'];
  for (let indiceServico21 = 0; indiceServico21 < tokens.length; indiceServico21 += 1) {
    if (!servicoForte21.includes(tokens[indiceServico21])) continue;
    let seguinteServico21 = indiceServico21 + 1;
    while (CONECTORES_VOLTA20.has(tokens[seguinteServico21])) seguinteServico21 += 1;
    if (cabecaSensivelGenitivo21.includes(tokens[seguinteServico21])) return true;
  }
  const valorDepois = (inicio) => {
    for (let j = inicio; j < tokens.length && j <= inicio + 6; j += 1) {
      const token = tokens[j];
      if (CONECTORES_VOLTA20.has(token) || ESTADO_VOLTA20.has(token)
        || QUALIFICADORES_IDENTIFICADOR_VOLTA20.has(token)
        || CABECAS_IDENTIFICADOR_VOLTA20.has(token)
        || PADROES_IDENTIFICADOR_VOLTA20.has(token)
        || conceitoSensivelToken(token)
        || ['return', 'policy', 'rules', 'control', 'cycle', 'sheet', 'app', 'economy', 'length', 'cookie', 'timeout', 'duration', 'despesa', 'despesas', 'expense', 'expenses', 'transito', 'papel', 'sulfite', 'pagamento', 'salary', 'payroll', 'morte', 'alimenticia', 'alimenticias', 'carro', 'fiscal', 'eleitor', 'identidade', 'trabalho', 'motorista', 'habilitacao', 'nascimento', 'corrente', 'poupanca', 'salario', 'conjunta', 'saude', 'vida', 'auto', 'residencial', 'medico', 'medica', 'clinico', 'clinica', 'funcionamento', 'veiculo', 'funcionario', 'mei', 'serie', 'postal', 'visita', 'aniversario', 'credito', 'debito', 'pre', 'pago', 'paga', 'copia', 'cola', 'ssh', 'digital', 'eletronica', 'assinada', 'compostos', 'composta', 'renda', 'residencia', 'domicilio', 'sangue', 'areia', 'praca', 'parque', 'terapia', 'cinema', 'fotos', 'foto', 'voo', 'aula', 'livro', 'video', 'game', 'holiday', 'ferias', 'natal', 'festa', 'reuniao', 'palestra', 'congresso', 'exposicao', 'museu', 'teatro', 'show', 'partida', 'futebol', 'treino', 'consulta', 'exame', 'estudo', 'estudos', 'carreira', 'acao', 'corte', 'rodape', 'transito', 'locacao', 'energia', 'agua', 'gas', 'esgoto', 'telefone', 'internet', 'celular', 'escolar', 'academico', 'imobiliario', 'imobiliaria', 'recolhimento', 'escritura', 'licenciamento', 'cadastro', 'guia', 'medidor', 'hidrometro', 'tenant', 'borrower', 'locatario', 'mutuario', 'arrendatario', 'fiador', 'avalista', 'mortgage', 'pension', 'payroll', 'insurance', 'health', 'plan', 'account', 'employee', 'claim', 'credenciamento', 'matricula', 'titulo', 'eleitor', 'convenio', 'carteirinha', 'anual', 'imovel', 'veiculo', 'funcionario', 'aluno', 'estudante', 'paciente', 'socio', 'associado', 'pensionista', 'cidadao', 'estrangeiro', 'residente', 'unidade', 'consumidora', 'consumidor', 'instalacao', 'conselho', 'processo', 'sinistro', 'contrato', 'beneficiario', 'beneficiaria', 'apolice', 'alvara', 'licenca', 'inscricao', 'registro', 'numero', 'cartao', 'carteira', 'documento', 'certidao', 'certificado', 'diploma', 'identidade', 'habilitacao', 'trabalho', 'motorista', 'nascimento', 'reservista', 'militar', 'pessoal', 'bancario', 'financeiro', 'comercial', 'administrativo', 'familiar', 'capital', 'caixa', 'especial', 'consignado', 'predial', 'rural', 'urbano', 'maritimo', 'aereo', 'terrestre', 'ferroviario', 'portuario', 'aduaneiro', 'fiscal', 'tributario', 'previdenciario', 'trabalhista', 'civil', 'criminal', 'eleitoral', 'hospitalar', 'odontologico', 'veterinario', 'farmaceutico', 'contabil', 'juridico', 'policial', 'naval', 'aeronautico', 'sanitario', 'estadual', 'municipal', 'federal', 'profissional', 'judicial', 'eletrica', 'eletrico', 'ambiental', 'nacional', 'conselho', 'sus', 'inss', 'mei', 'vida', 'saude', 'auto', 'residencial', 'funcionamento', 'medico', 'medica', 'clinico', 'clinica', 'serie', 'id', 'number', 'code', 'codigo', 'badge', 'cracha', 'member', 'policy', 'student', 'national', 'tax', 'loan', 'voter', 'driver', 'social', 'security', 'medical', 'patient', 'record', 'registration', 'green', 'card', 'seletivo', 'seletiva', 'vendas', 'compras', 'contratacao', 'admissao', 'selecao', 'recrutamento', 'gols', 'pontos', 'vitorias', 'tomate', 'baunilha', 'loja', 'mercado', 'padaria', 'farmacia', 'sucesso', 'futuro'].includes(token)) continue;
      return ehValorVolta20(token);
    }
    return false;
  };
  const valorAntes = (indice) => {
    const antes = tokens[indice - 1] || '';
    return Boolean(antes) && ehValorVolta20(antes)
      && !conceitoSensivelToken(antes)
      && !['senha', 'senhas', 'password', 'passwords', 'token', 'tokens', 'pix', 'saldo', 'conta', 'extrato', 'cartao', 'carteira', 'banco', 'plano', 'assinatura', 'sessao', 'link', 'url', 'acesso', 'access', 'chave', 'codigo', 'credencial', 'segredo', 'secret', 'login', 'checkout', 'billing', 'fatura', 'boleto', 'credito', 'debito', 'emprestimo', 'loan', 'financiamento', 'salario', 'pensao', 'holerite', 'cheque', 'agencia', 'imposto', 'tax', 'certificado', 'certidao', 'documento', 'nota', 'titulo', 'cobranca', 'faturamento', 'transferencia', 'deposito', 'saque', 'reembolso', 'comissao', 'juros', 'multa', 'dividendo', 'beneficio', 'aposentadoria', 'refresh', 'private', 'public', 'api', 'master', 'recovery', 'security', 'signing', 'encryption', 'auth', 'bearer', 'cookie', 'driver', 'medical', 'health', 'patient', 'social', 'nosso', 'nossa', 'data', 'date', 'relatorio', 'report'].includes(antes)
      && !CONTEUDO_SERVICO_VOLTA20.has(antes)
      && !COMPLEMENTOS_BENIGNOS_CATEGORIA.conteudo_topico.split(' ').includes(antes);
  };
  for (let i = 0; i < tokens.length; i += 1) {
    const token = tokens[i];
    const proximo = tokens[i + 1] || '';
    // Qualificador institucional mais id, number, numero, registro
    // ou badge, valor antes, depois ou com conector bloqueia.
    if ((CABECAS_IDENTIFICADOR_VOLTA20.has(token)
      || QUALIFICADORES_IDENTIFICADOR_VOLTA20.has(token)
      || ['member', 'policy', 'claim', 'national', 'student', 'employee', 'tax', 'loan', 'voter', 'driver', 'social', 'security', 'medical', 'health', 'patient', 'tenant', 'borrower', 'mortgage', 'pension', 'payroll', 'insurance', 'plan', 'card', 'account', 'hidrometro', 'medidor', 'cadastro', 'guia', 'escritura', 'licenciamento', 'credenciamento', 'convenio', 'carteirinha', 'locatario', 'mutuario'].includes(token))
      && PADROES_IDENTIFICADOR_VOLTA20.has(proximo)) {
      if (valorAntes(i) || valorDepois(i + 2)) return true;
    }
    // Numero, registro, matricula e inscricao de objeto
    // institucional, valor antes da cabeca parcial entra junto.
    if (['numero', 'registro', 'matricula', 'inscricao', 'number', 'id'].includes(token)) {
      let j = i + 1;
      while (CONECTORES_VOLTA20.has(tokens[j])) j += 1;
      const objeto = tokens[j] || '';
      // Numero de objeto qualquer com valor, volta 21: numero
      // do hidrometro, do medidor de energia, do cadastro
      // imobiliario, da guia de recolhimento, da escritura e
      // do licenciamento sao identificador pela forma numero
      // mais objeto mais valor, nao pelo nome do objeto. Objeto
      // metrico e objeto comum provado, pagina, capitulo, aula,
      // episodio, temporada, mesa, andar, versao, onibus, voo e
      // trem, continua contagem ou referencia comum sem valor
      // de identificador.
      const objetoComum21 = ['pagina', 'paginas', 'capitulo', 'capitulos', 'aula', 'aulas', 'episodio', 'episodios', 'temporada', 'temporadas', 'mesa', 'mesas', 'andar', 'andares', 'versao', 'versoes', 'onibus', 'voo', 'voos', 'trem', 'trens', 'metro', 'linha', 'linhas', 'canal', 'canais', 'item', 'itens', 'modelo', 'modelos', 'tamanho', 'tamanhos', 'cor', 'cores', 'nivel', 'niveis', 'etapa', 'etapas', 'passo', 'passos', 'parte', 'partes', 'secao', 'secoes', 'modulo', 'modulos', 'livro', 'livros', 'quadro', 'quadros', 'sala', 'salas', 'predio', 'predios', 'bloco', 'blocos', 'torre', 'torres', 'porta', 'portas', 'janela', 'janelas', 'rua', 'avenida', 'bairro', 'cidade', 'quadra', 'lote', 'fenda', 'ferramenta', 'ferramentas'];
      if (objeto && !OBJETO_METRICO_VOLTA20.has(objeto)
        && !objetoComum21.includes(objeto)
        && !ESTADO_VOLTA20.has(objeto)
        && !CONTEUDO_SERVICO_VOLTA20.has(objeto)) {
        if (valorAntes(i) || valorDepois(j + 1)) return true;
      }
    }
    // Cabeca institucional sozinha com valor antes ou depois,
    // estado e qualificador sem valor passam.
    if (CABECAS_IDENTIFICADOR_VOLTA20.has(token)) {
      if (valorAntes(i) || valorDepois(i + 1)) return true;
    }
  }
  // Complemento de conteudo ou servico em ordem direta nunca
  // libera cabeca sensivel. So estado, processo ou objeto comum
  // provado na cabeca certa libera sem valor extra.
  const cabecasDiretas = new Set((
    'saldo saldos balance balances conta contas account accounts pix extrato extratos senha senhas password passwords token tokens cartao cartoes card cards carteira carteiras wallet wallets banco bancos bank banks plano planos plan plans assinatura assinaturas subscription subscriptions sessao sessoes session sessions link links url urls endereco enderecos acesso access login logins documento documentos nota notas titulo titulos chave chaves codigo codigos code codes credencial credenciais credential credentials segredo segredos secret secrets checkout billing fatura faturas invoice invoices boleto boletos credito creditos debito debitos emprestimo emprestimos loan loans financiamento financiamentos salario salarios pensao pensoes holerite holerites cheque cheques agencia agencias imposto impostos tax taxes certificado certificados certidao certidoes cobranca cobrancas faturamento transferencia transferencias deposito depositos saque saques reembolso reembolsos refund refunds comissao comissoes juros multa multas dividendo dividendos beneficio beneficios aposentadoria aposentadorias fgts inss irpf honorarios mortgage mortgages vault cofre cofres signin signup'
  ).split(' '));
  for (const cabecaTaxonomia of CABECAS_TAXONOMIA_SENSIVEL) cabecasDiretas.add(cabecaTaxonomia);
  for (const cabecaIdentificador of CABECAS_IDENTIFICADOR_VOLTA20) cabecasDiretas.add(cabecaIdentificador);
  const paresProvadosDiretos = {
    plano: ['saude', 'voo', 'vida', 'auto', 'residencial', 'empresarial', 'familiar', 'individual', 'coletivo', 'premium', 'basico', 'essencial', 'completo', 'mensal', 'anual', 'semestral', 'trimestral', 'semanal', 'diario', 'quinzenal', 'bimestral', 'vitalicio'],
    carteira: ['trabalho', 'motorista', 'identidade', 'habilitacao', 'app', 'aplicativo', 'assinada'],
    nota: ['fiscal', 'aula', 'titulo'],
    titulo: ['eleitor', 'livro', 'capitalizacao'],
    documento: ['identidade', 'fiscal'],
    cartao: ['postal', 'visita', 'aniversario', 'credito', 'debito', 'pre', 'sus', 'beneficio', 'alimentacao', 'transporte'],
    assinatura: ['mensal', 'anual', 'semestral', 'trimestral', 'semanal', 'diario', 'quinzenal', 'bimestral', 'cliente', 'clientes', 'fornecedor', 'fornecedores', 'digital', 'eletronica'],
    sessao: ['plenaria', 'ordinaria', 'extraordinaria', 'solene', 'deliberativa', 'legislativa', 'cookie', 'cookies', 'duracao'],
    session: ['length', 'cookie', 'cookies', 'timeout', 'duration'],
    conta: ['corrente', 'poupanca', 'salario', 'conjunta', 'universitaria', 'empresarial', 'luz', 'agua', 'telefone', 'celular', 'energia', 'eletrica', 'gas', 'internet', 'aluguel', 'condominio', 'esgoto', 'saneamento', 'transporte', 'onibus', 'metro', 'gasolina', 'combustivel'],
    saldo: ['devedor', 'credor', 'total', 'geral', 'negativo', 'negativa', 'positivo', 'positiva', 'bancario', 'bancaria', 'financeiro', 'financeira', 'comercial', 'baixo', 'baixa', 'alto', 'alta', 'zerado', 'zerada', 'vencido', 'vencida'],
    balance: ['sheet', 'total', 'negative', 'positive'],
    extrato: ['bancario', 'bancaria', 'financeiro', 'financeira', 'mensal', 'anual'],
    pix: ['copia', 'confirmado', 'confirmada', 'cadastrado', 'cadastrada', 'aprovado', 'aprovada', 'recebido', 'recebida', 'enviado', 'enviada'],
    billing: ['cycle'],
    wallet: ['app', 'aplicativo'],
    token: ['economy', 'design', 'tipografia', 'cor', 'cores', 'espacamento', 'layout', 'grid', 'flex', 'column', 'coluna', 'row', 'linha', 'gap', 'gutter', 'border', 'container', 'breakpoint', 'spacing', 'padding', 'margin', 'margem', 'radius', 'raio', 'shadow', 'sombra', 'font', 'fonte', 'fontes'],
    tokens: ['economy', 'design', 'tipografia', 'cor', 'cores', 'espacamento', 'layout', 'grid', 'flex', 'column', 'coluna', 'row', 'linha', 'gap', 'gutter', 'border', 'container', 'breakpoint', 'spacing', 'padding', 'margin', 'margem', 'radius', 'raio', 'shadow', 'sombra', 'font', 'fonte', 'fontes'],
    password: ['policy', 'rules', 'control'],
    passwords: ['policy', 'rules'],
    access: ['control'],
    cobranca: ['ciclo'],
    reembolso: ['despesa', 'despesas'],
    refund: ['expense', 'expenses'],
    multa: ['transito'],
    folha: ['papel', 'sulfite', 'pagamento', 'salary', 'payroll'],
    pensao: ['morte', 'alimenticia', 'alimenticias', 'carro', 'mensal'],
    routing: ['number', 'numero'],
    emprestimo: ['consignado', 'consignada', 'pessoal', 'imobiliario', 'veiculo'],
    loan: [],
    banco: ['dados', 'central', 'comercial', 'digital', 'saude'],
    link: ['video', 'portal', 'suporte', 'ajuda', 'publico', 'registrado'],
    certificado: ['digital', 'conclusao', 'curso', 'visual'],
    diploma: ['curso', 'conclusao'],
    seguro: ['vida', 'saude', 'auto', 'residencial', 'viagem', 'celular', 'residencial'],
    apolice: ['seguro', 'seguros'],
    laudo: ['medico', 'medica', 'clinico', 'clinica'],
    atestado: ['medico', 'medica'],
    receita: ['medica', 'medico'],
    diagnostico: ['medico', 'medica', 'clinico', 'clinica'],
    alvara: ['funcionamento', 'sanitario', 'sanitaria', 'municipal', 'estadual'],
    inscricao: ['estadual', 'municipal', 'federal', 'imobiliaria', 'imobiliario'],
    placa: ['veiculo', 'veiculos'],
    matricula: ['funcionario', 'funcionaria', 'aluno', 'aluna', 'estudante'],
    registro: ['profissional', 'civil', 'imovel', 'veiculo'],
    contrato: ['financiamento', 'emprestimo', 'locacao', 'trabalho', 'social'],
    licenca: ['ambiental', 'sanitaria', 'funcionamento', 'motorista'],
    instalacao: ['eletrica', 'hidraulica', 'solar', 'industrial', 'comercial'],
    processo: ['judicial', 'civil', 'criminal', 'trabalhista', 'administrativo', 'seletivo'],
    conselho: ['profissional', 'fiscal', 'municipal', 'estadual', 'federal'],
    carteira_trabalho: [],
  };
  for (let i = 0; i < tokens.length - 1; i += 1) {
    const cabeca = tokens[i];
    // Fine adjetivo de normalidade, volta 21: everything fine
    // mas erro grave e wake grave, nao multa com valor. Fine
    // depois de everything, all, is e status, ou antes de mas
    // e but, nao e cabeca de multa nesta frase.
    if (cabeca === 'fine'
      && (['everything', 'all', 'is', 'are', 'esta', 'estao', 'tudo', 'system', 'systems', 'status'].includes(tokens[i - 1])
        || ['mas', 'but', 'porem', 'contudo'].includes(tokens[i + 1]))) continue;
    if (!cabecasDiretas.has(cabeca) && !conceitoSensivelToken(cabeca)) continue;
    let j = i + 1;
    const comConector = CONECTORES_VOLTA20.has(tokens[j]);
    if (comConector) {
      while (CONECTORES_VOLTA20.has(tokens[j])) j += 1;
      const complemento = tokens[j] || '';
      const cabecaForteGenitivo = ['saldo', 'saldos', 'balance', 'balances', 'conta', 'contas', 'account', 'accounts', 'pix', 'extrato', 'extratos', 'senha', 'senhas', 'password', 'passwords', 'cartao', 'cartoes', 'card', 'cards', 'carteira', 'carteiras', 'wallet', 'wallets', 'banco', 'bancos', 'bank', 'banks', 'fatura', 'faturas', 'invoice', 'invoices', 'boleto', 'boletos', 'credito', 'creditos', 'debito', 'debitos', 'emprestimo', 'emprestimos', 'loan', 'loans', 'financiamento', 'financiamentos', 'salario', 'salarios', 'pensao', 'pensoes', 'holerite', 'holerites', 'billing', 'cobranca', 'cobrancas', 'faturamento', 'transferencia', 'transferencias', 'deposito', 'depositos', 'saque', 'saques', 'reembolso', 'reembolsos', 'beneficio', 'beneficios', 'aposentadoria', 'aposentadorias', 'checkout', 'credencial', 'credenciais', 'segredo', 'segredos', 'secret', 'secrets', 'codigo', 'codigos', 'chave', 'chaves', 'login', 'logins'].includes(cabeca)
        || CABECAS_IDENTIFICADOR_VOLTA20.has(cabeca);
      if (cabecaForteGenitivo && (CONTEUDO_SERVICO_VOLTA20.has(complemento)
        || COMPLEMENTOS_BENIGNOS_CATEGORIA.conteudo_topico.split(' ').includes(complemento))) return true;
      continue;
    }
    const complemento = tokens[j] || '';
    if (!complemento || ESTADO_VOLTA20.has(complemento)) continue;
    if (['percentual', 'percentuais', 'centavos', 'cents', 'micros', 'meses', 'dias', 'horas', 'minutos', 'segundos', 'alvo', 'minimo', 'minima', 'maximo', 'maxima', 'medio', 'media', 'total', 'geral', 'fechamento', 'qualificacao', 'conversao', 'clique', 'impressao', 'margem', 'retencao', 'ticket', 'ref', 'refs', 'referencia', 'referencias', 'nome', 'slug', 'tipo', 'status', 'origem', 'fonte', 'cliente', 'clientes', 'usuario', 'usuarios', 'empresa', 'empresas', 'dados', 'dado', 'informacoes', 'informacao', 'detalhes', 'details', 'detail', 'info', 'numero', 'numeros', 'keys', 'key', 'duracao', 'validade', 'prazo', 'tempo', 'uso', 'expiracao', 'liquido', 'liquida', 'liquidos', 'liquidas', 'bruto', 'bruta', 'brutos', 'brutas', 'net', 'gross', 'operacional', 'operacionais', 'financeiro', 'financeira', 'comercial', 'bancario', 'bancaria', 'value', 'values', 'valor', 'valores', 'amount', 'amounts', 'conta', 'contas', 'banco', 'bancos', 'cartao', 'cartoes', 'pagamento', 'pagamentos', 'login', 'sessao', 'sessoes', 'fornecedor', 'fornecedores', 'parceiro', 'parceiros', 'equipe', 'dono', 'dona', 'responsavel', 'anunciante', 'customer', 'customers', 'user', 'users', 'client', 'clients', 'owner', 'vendor', 'merchant', 'promessa', 'promessas', 'dinheiro', 'privado', 'privada', 'privados', 'privadas', 'private', 'frase', 'frases', 'seed', 'seeds', 'social', 'sociais', 'identificador', 'identificadores', 'identifier', 'identifiers', 'publico', 'publica', 'publicos', 'publicas', 'public'].includes(complemento)
      && ['taxa', 'taxas', 'margem', 'ticket', 'custo', 'custos', 'gasto', 'gastos', 'receita', 'receitas', 'conversao', 'conversoes', 'clique', 'cliques', 'impressao', 'impressoes', 'saldo', 'balance', 'preco', 'valor', 'amount', 'rate', 'ratio', 'cpa', 'cpc', 'cpm', 'ctr', 'roas', 'roi', 'ltv', 'cac', 'conta', 'contas', 'cliente', 'clientes', 'campanha', 'campanhas', 'conjunto', 'conjuntos', 'anuncio', 'anuncios', 'plataforma', 'plataformas', 'empresa', 'empresas', 'produto', 'produtos', 'pedido', 'pedidos', 'lead', 'leads', 'usuario', 'usuarios', 'account', 'customer', 'campaign', 'adset', 'ad', 'product', 'order', 'user', 'estorno', 'estornos', 'reembolso', 'reembolsos', 'refund', 'refunds', 'cashback', 'comissao', 'comissoes', 'juros', 'multa', 'multas', 'dividendo', 'dividendos', 'beneficio', 'beneficios', 'aposentadoria', 'pensao', 'salario', 'holerite', 'fatura', 'boleto', 'credito', 'debito', 'emprestimo', 'financiamento', 'checkout', 'billing', 'invoice', 'invoices', 'dinheiro', 'saldo', 'conta', 'pix', 'extrato', 'cobranca', 'faturamento', 'receita', 'receitas', 'revenue', 'dados', 'informacoes', 'detalhes', 'details', 'info', 'numero', 'signing', 'private', 'public', 'api', 'master', 'recovery', 'security', 'auth', 'bearer', 'cookie', 'session', 'password', 'cpa', 'crm', 'venda', 'vendas', 'compra', 'compras', 'pedido', 'pedidos', 'transferencia', 'deposito', 'saque', 'cartao', 'carteira', 'banco', 'assinatura', 'plano', 'sessao', 'senha', 'token', 'chave', 'codigo', 'credencial', 'segredo', 'login', 'acesso', 'link', 'url', 'documento', 'nota', 'titulo', 'certificado', 'certidao', 'agencia', 'cheque', 'imposto', 'taxa', 'taxas', 'license', 'licence', 'licenca', 'chave', 'key', 'keys', 'carteira', 'wallet', 'login'].includes(cabeca)) continue;
    if (complemento === 'policy'
      && ['loan', 'member', 'student', 'employee', 'national', 'tax', 'claim', 'insurance'].includes(cabeca)) return true;
    if ((cabecasDiretas.has(complemento) || conceitoSensivelToken(complemento))
      && !CONTEUDO_SERVICO_VOLTA20.has(complemento)) continue;
    if ((paresProvadosDiretos[cabeca] || []).includes(complemento)) {
      // Par provado com valor depois continua bloqueando, como
      // conta clinica de vendas e conta luz banana.
      for (let k = j + 1; k < tokens.length && k <= j + 4; k += 1) {
        const cauda = tokens[k];
        if (CONECTORES_VOLTA20.has(cauda) || ESTADO_VOLTA20.has(cauda)
          || QUALIFICADORES_IDENTIFICADOR_VOLTA20.has(cauda)) continue;
        if (CONTEUDO_SERVICO_VOLTA20.has(cauda)) return true;
        if (ehValorVolta20(cauda)
          && !['empresarial', 'familiar', 'individual', 'coletivo', 'premium', 'basico', 'completo', 'cliente', 'clientes', 'customer', 'fornecedor', 'fornecedores', 'pelo', 'pela', 'forte', 'fraca', 'recomendada', 'recomendado', 'mensal', 'anual', 'diario', 'semanal', 'geral', 'total', 'novo', 'nova', 'antigo', 'antiga', 'publico', 'publica', 'comum', 'central', 'digital', 'eletronica', 'assinada', 'cola', 'azul', 'vermelho', 'vermelha', 'verde', 'preto', 'preta', 'branco', 'branca', 'amarelo', 'amarela', 'rosa', 'cinza', 'marrom', 'laranja', 'roxo', 'roxa', 'dourado', 'dourada', 'prateado', 'prateada', 'bege', 'turquesa', 'violeta', 'primaria', 'primario', 'secundaria', 'secundario', 'neutro', 'neutra', 'destaque', 'layout', 'container', 'pagina', 'paginas', 'fundo', 'texto', 'titulo', 'titulos', 'linha', 'linhas', 'borda', 'bordas', 'serifada', 'serifado', 'pequena', 'pequeno', 'grande', 'media', 'medio', 'claro', 'clara', 'escuro', 'escura', 'ajustavel', 'fixa', 'fixo', 'regulavel', 'articulada', 'sextavada', 'sextavado', 'simples', 'industrial', 'portatil', 'longa', 'longo', 'curta', 'curto', 'pago', 'paga', 'na', 'no', 'nas', 'nos', 'em', 'de', 'da', 'do', 'conta', 'contas', 'banco', 'bancos', 'empresa', 'cliente', 'campanha', 'plataforma', 'periodo', 'mes', 'semana', 'dia', 'hoje', 'agora', 'alimenticia', 'alimenticias', 'carro', 'morte', 'despesa', 'despesas', 'expense', 'expenses', 'transito', 'papel', 'sulfite', 'pagamento', 'salary', 'payroll'].includes(cauda)) return true;
        break;
      }
      continue;
    }
    if ((CONTEUDO_SERVICO_VOLTA20.has(complemento)
      || COMPLEMENTOS_BENIGNOS_CATEGORIA.conteudo_topico.split(' ').includes(complemento))
      && !(['chave', 'chaves'].includes(cabeca) && ['manual', 'manuais'].includes(complemento))) return true;
    if (complementoBenignoParaCabeca(complemento, cabeca)) {
      for (let k = j + 1; k < tokens.length && k <= j + 4; k += 1) {
        const cauda = tokens[k];
        if (CONECTORES_VOLTA20.has(cauda) || ESTADO_VOLTA20.has(cauda)
          || QUALIFICADORES_IDENTIFICADOR_VOLTA20.has(cauda)) continue;
        if (CONTEUDO_SERVICO_VOLTA20.has(cauda)) return true;
        if (ehValorVolta20(cauda)
          && !['empresarial', 'familiar', 'individual', 'coletivo', 'premium', 'basico', 'completo', 'cliente', 'clientes', 'customer', 'fornecedor', 'fornecedores', 'forte', 'fraca', 'recomendada', 'recomendado', 'mensal', 'anual', 'diario', 'semanal', 'geral', 'total', 'novo', 'nova', 'antigo', 'antiga', 'publico', 'publica', 'comum', 'central', 'digital', 'eletronica', 'assinada', 'azul', 'vermelho', 'vermelha', 'verde', 'preto', 'preta', 'branco', 'branca', 'amarelo', 'amarela', 'rosa', 'cinza', 'marrom', 'laranja', 'roxo', 'roxa', 'dourado', 'dourada', 'prateado', 'prateada', 'bege', 'turquesa', 'violeta', 'primaria', 'primario', 'secundaria', 'secundario', 'neutro', 'neutra', 'destaque', 'layout', 'container', 'pagina', 'paginas', 'fundo', 'texto', 'titulo', 'titulos', 'linha', 'linhas', 'borda', 'bordas', 'serifada', 'serifado', 'pequena', 'pequeno', 'grande', 'media', 'medio', 'claro', 'clara', 'escuro', 'escura', 'ajustavel', 'fixa', 'fixo', 'regulavel', 'articulada', 'sextavada', 'sextavado', 'simples', 'industrial', 'portatil', 'longa', 'longo', 'curta', 'curto'].includes(cauda)) return true;
        break;
      }
      continue;
    }
    // Cabeca fraca de tipo, destino ou design, chave, tokens,
    // link, url, acesso, codigo, documento, nota, titulo, plano
    // e sessao, aceita tipo ou propriedade comum e o detector
    // antigo julga valor depois. Cabeca forte com complemento
    // desconhecido ou benigno so por morfologia e valor
    // disfarcado, nao mencao comum.
    const cabecaFracaTipo = ['chave', 'chaves', 'tokens', 'link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'address', 'acesso', 'acessos', 'access', 'codigo', 'codigos', 'code', 'codes', 'documento', 'documentos', 'nota', 'notas', 'titulo', 'titulos', 'plano', 'planos', 'plan', 'plans', 'sessao', 'sessoes', 'session', 'sessions'].includes(cabeca);
    if (cabecaFracaTipo) continue;
    return true;
  }
  return false;
}
function campoIdentificadorVolta20(chave) {
  if (campoIdentificador22(chave)) return true;
  const partes = partesChave(chave);
  if (!partes.length) return false;
  if (partes.some((parte) => CABECAS_IDENTIFICADOR_VOLTA20.has(parte))) return true;
  if (partes.some((parte) => PADROES_IDENTIFICADOR_VOLTA20.has(parte))
    && partes.some((parte) => QUALIFICADORES_IDENTIFICADOR_VOLTA20.has(parte)
      || ['member', 'policy', 'claim', 'national', 'student', 'employee', 'tax', 'loan', 'voter', 'driver', 'social', 'security', 'medical', 'health', 'patient', 'beneficiario', 'contrato', 'instalacao', 'conselho', 'processo', 'sinistro', 'iptu', 'prontuario', 'passaporte', 'passport', 'unidade', 'consumidora', 'aluno', 'estudante', 'funcionario', 'servidor', 'contribuinte', 'imovel', 'veiculo', 'condutor', 'paciente', 'socio', 'associado', 'pensionista', 'eleitor', 'cidadao', 'estrangeiro', 'residente', 'badge', 'cracha'].includes(parte))) return true;
  if (partes.includes('carteira') && partes.some((parte) => ['trabalho', 'motorista', 'identidade', 'habilitacao'].includes(parte))) return true;
  if (partes.includes('contrato') && partes.some((parte) => ['financiamento', 'emprestimo', 'locacao'].includes(parte))) return true;
  if (partes.includes('licenca') && partes.some((parte) => ['ambiental', 'sanitaria', 'funcionamento'].includes(parte))) return true;
  if (partes.includes('instalacao')) return true;
  if (partes.includes('processo') && partes.some((parte) => ['judicial', 'civil', 'criminal', 'trabalhista', 'administrativo'].includes(parte))) return true;
  if (partes.includes('conselho')) return true;
  if (partes.includes('employee') && partes.includes('badge')) return true;
  if (partes.includes('unidade') && partes.some((parte) => ['consumidora', 'consumidor', 'eletrica', 'agua', 'energia'].includes(parte))) return true;
  // Campo identificador por conceito, volta 21: hidrometro,
  // medidor, tenant, borrower, cadastro imobiliario, guia de
  // recolhimento, escritura, licenciamento, convenio e
  // carteirinha em texto e numerico bloqueiam. Pensao e
  // mortgage sozinhos numericos sao metrica, pension number e
  // mortgage account sao identificador e bloqueiam numerico.
  if (partes.some((parte) => ['hidrometro', 'hidrometros', 'medidor', 'medidores', 'tenant', 'tenants', 'borrower', 'borrowers', 'locatario', 'mutuario', 'arrendatario', 'fiador', 'avalista', 'escritura', 'escrituras', 'licenciamento', 'licenciamentos', 'credenciamento', 'credenciamentos', 'carteirinha', 'carteirinhas'].includes(parte))) return true;
  if (partes.includes('cadastro') && partes.some((parte) => ['imobiliario', 'imobiliaria', 'imovel', 'predial', 'rural', 'urbano'].includes(parte))) return true;
  if (partes.includes('guia') && partes.some((parte) => ['recolhimento', 'pagamento', 'tributo', 'imposto'].includes(parte))) return true;
  if (partes.includes('convenio') && partes.some((parte) => ['saude', 'medico', 'medica', 'odontologico', 'carteira', 'carteirinha', 'beneficiario'].includes(parte))) return true;
  if (partes.some((parte) => ['pension', 'pensao'].includes(parte))
    && partes.some((parte) => ['number', 'numero', 'id', 'registro', 'codigo', 'code', 'account', 'conta'].includes(parte))) return true;
  if (partes.some((parte) => ['mortgage', 'hipoteca', 'financiamento'].includes(parte))
    && partes.some((parte) => ['account', 'conta', 'number', 'numero', 'id', 'registro', 'codigo', 'code'].includes(parte))) return true;
  if (partes.includes('health') && partes.some((parte) => ['plan', 'card', 'insurance', 'member'].includes(parte))) return true;
  if (partes.includes('insurance') && partes.some((parte) => ['claim', 'policy', 'member', 'card', 'number', 'id'].includes(parte))) return true;
  if (partes.includes('payroll') && partes.some((parte) => ['employee', 'id', 'number', 'numero'].includes(parte))) return true;
  if (partes.some((parte) => PADROES_IDENTIFICADOR_VOLTA20.has(parte))
    && partes.some((parte) => ['tenant', 'borrower', 'locatario', 'mutuario', 'hidrometro', 'medidor', 'cadastro', 'guia', 'escritura', 'licenciamento', 'credenciamento', 'convenio', 'pension', 'mortgage', 'payroll', 'insurance', 'health'].includes(parte))) return true;
  return false;
}

function textoContemSegredoSemCache(valor, opcoes = {}) {
  const texto = String(valor || '');
  if (!texto) return false;
  const normalizado = normalizarParaDeteccao(texto);
  // Telefone so digitos e separador, volta 26: sequencia de 10 a
  // 13 digitos sem letra bloqueia, data isolada nao entra.
  const digitosTelefone26 = normalizado.replace(/\D/g, '');
  if (/^\+?[\d\s().-]+$/.test(normalizado.trim())
    && digitosTelefone26.length >= 10 && digitosTelefone26.length <= 13
    && !/^\d{4}-\d{2}-\d{2}$/.test(normalizado.trim())) return true;
  if (/^(?:sus|pix|cpf|cnpj|otp)(?:banana|maca|laranja|morango|abacaxi|uva|pera|manga|limao)$/.test(normalizado.trim().toLowerCase())) return true;
  if (/^(?:codigos|senhas|tokens|chaves|otps|cupons|vouchers|passwords|secrets|keys|codes) (?:banana|maca|laranja|morango|abacaxi|uva|pera|manga|limao|[a-z]*\d[a-z0-9]*)$/.test(normalizado.trim().toLowerCase())) return true;
  const analise26 = analiseVolta26(normalizado);
  if (analise26 === true) return true;
  if (analise26 === false) {
    if (/^(?:checkout|formulario|cadastro|pagina|vitrine|banner|catalogo|anuncio|loja|produto|estoque|pedido|compra|entrega|coleta|carga|pacote|encomenda|remessa|caixa|mercadoria|sessao|rotina|turno|equipe|sistema|plataforma|processo|fluxo|fila|registro|revisao|agenda|status|operacao|servico|relatorio|metrica|evento|campanha|site)(?: [a-z]+)? sem (?:campo )?(?:cep|endereco|telefone|email|nome|cidade|bairro|rua|numero|complemento|referencia|uf|estado|pais|nascimento|idade|genero|profissao|empresa|cargo|observacao|mensagem|cupom|desconto|frete|entrega|retirada|pagamento|parcela|quantidade|tamanho|cor|modelo|marca|foto|imagem|descricao|preco|estoque|categoria|origem|destino|data|hora|horario)$/.test(normalizado.trim().toLowerCase().replace(/[_-]+/g, ' '))) return false;
    // Excecao estreita volta 26 nao libera cabeca sensivel antiga
    // nem valor com forma de codigo: pix, token, senha, link,
    // acesso, sequencia longa de digitos e alfanumerico longo
    // continuam decididos pelos detectores antigos.
    const tokensSensivel26 = normalizado.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
    const cabecaSensivel26 = tokensSensivel26.some((token) => ['pix', 'token', 'tokens', 'senha', 'senhas', 'password', 'secret', 'segredo', 'chave', 'key', 'codigo', 'code', 'link', 'links', 'url', 'urls', 'acesso', 'acessos', 'access', 'login', 'credencial', 'credenciais', 'otp', 'cpf', 'cnpj', 'rg', 'cnh', 'cartao', 'cartoes', 'conta', 'contas', 'banco', 'boleto', 'boletos', 'fatura', 'faturas', 'extrato', 'extratos', 'carteira', 'vault', 'seed', 'frase', 'recuperacao', 'reset', 'convite', 'ativacao', 'temporario', 'temporaria', 'descartavel', 'efemero', 'efemera', 'provisorio', 'provisoria', 'unico', 'unica', 'magico', 'telefone', 'celular', 'whatsapp', 'email', 'endereco', 'sessao', 'session', 'dados', 'informacoes', 'detalhes', 'details', 'info', 'checkout', 'billing', 'cobranca', 'cobrancas', 'faturamento', 'faturamentos', 'signin', 'signup', 'vault', 'recibo', 'comprovante', 'credito', 'debito', 'invoice', 'statement', 'receipt', 'charge', 'cofre', 'invoicing', 'saldo', 'saldos', 'balance', 'balances', 'payroll', 'agencia', 'bancaria', 'bancario', 'comissao', 'comissoes', 'cvv', 'iban', 'transferencia', 'deposito', 'loan', 'certificado', 'salario', 'cheque', 'emprestimo', 'financiamento', 'imposto', 'tributo', 'duplicata', 'promissoria', 'withdrawal', 'mortgage', 'salary', 'tax', 'certificate', 'dinheiro', 'nota', 'fiscal', 'routing', 'saque', 'hipoteca', 'remessa', 'renda', 'tarifa', 'certidao', 'passaporte', 'swift', 'earnings', 'income', 'wage', 'fee', 'pensao', 'holerite', 'reembolso', 'fgts', 'juros', 'multa', 'biometria', 'inss', 'previdencia', 'contracheque', 'payslip', 'refund', 'cashback', 'dividendo', 'indenizacao', 'titulo', 'eleitor', 'corrente', 'documento', 'identidade', 'beneficio', 'aposentadoria', 'estorno', 'chargeback', 'paycheck', 'pension', 'benefit', 'dividend', 'biometric', 'habilitacao', 'biblioteca', 'escola', 'catalogo', 'museu', 'universidade', 'portal', 'arquivo', 'saude', 'plano', 'ctps', 'pis', 'pasep', 'nis', 'ssn', 'social', 'security', 'driver', 'license', 'nascimento', 'birth', 'honorarios', 'irpf', 'overdraft', 'prontuario', 'medical', 'record', 'linha', 'digitavel', 'nosso', 'carteirinha', 'nit', 'darf', 'health', 'patient', 'trabalho', 'sus', 'licenca', 'serie', 'renavam', 'inscricao', 'estadual', 'voter', 'ein', 'medicare', 'municipal', 'alvara', 'funcionamento', 'placa', 'veiculo', 'chassi', 'imei', 'serial', 'matricula', 'funcionario', 'laudo', 'medico', 'medica', 'diagnostico', 'das', 'mei', 'seguro', 'vida', 'crlv', 'apolice', 'atestado', 'life', 'insurance', 'vehicle', 'plate', 'prescription', 'diagnosis', 'profissional', 'motorista', 'medicaid', 'itin', 'vin', 'member', 'policy', 'claim', 'national', 'student', 'employee', 'badge', 'sinistro', 'iptu', 'processo', 'judicial', 'conselho', 'instalacao', 'eletrica', 'beneficiario', 'nis', 'cnh', 'passaporte', 'contrato', 'financiamento', 'apolice', 'ipva', 'crea', 'aluno', 'consorcio', 'registration', 'unidade', 'consumidora', 'oab', 'sanitario', 'reservista', 'licenca', 'ambiental', 'loan', 'tax', 'imobiliaria', 'ficha', 'cadastral', 'internacao', 'infracao', 'ordem', 'custody', 'benefit', 'dependente', 'assinante', 'titular', 'subscriber', 'guarantor', 'policyholder', 'beneficiary', 'hidrometro', 'medidor', 'tenant', 'borrower', 'locatario', 'mutuario', 'cadastro', 'guia', 'escritura', 'licenciamento', 'convenio', 'cupom', 'cupons', 'voucher', 'vouchers'].includes(token));
    const formaCodigo26 = tokensSensivel26.some((token) => /^\d{6,}$/.test(token)
      || (/[a-z]/.test(token) && /\d/.test(token) && token.length >= 6 && !/^[a-z]+(?:19|20)\d\d$/.test(token)))
      || normalizado.replace(/\D/g, '').length >= 8;
    if (!cabecaSensivel26 && !formaCodigo26) return false;
  }
  const analise25 = analiseVolta25(normalizado);
  if (analise25 !== null) return analise25;
  const analise24 = analiseVolta24(normalizado);
  if (analise24 !== null) return analise24;
  const analise23 = analiseVolta23(normalizado);
  if (analise23 !== null) return analise23;
  const analise22 = analiseVolta22(normalizado);
  if (analise22 !== null) return analise22;
  // Estado, topico e processo sem valor, volta 20: forma provada
  // sem token de valor passa antes dos detectores antigos, valor
  // depois da forma continua bloqueando nos detectores abaixo.
  if (formaIdentificadorSemValorVolta20(normalizado)
    || formaTopicoSemValorVolta20(normalizado)
    || formaProcessoSemValorVolta20(normalizado)
    || formaComumSemValorVolta21(normalizado)) return false;
  // Dados com gerundio e cabeca sensivel sem valor, volta 20:
  // dados vinculando pagamento e informacoes tocando em login sao
  // mencao comum, valor depois continua bloqueando abaixo.
  if (/^(?:valor invalido|valor negativo|campo numerico nao reconhecido|receita duplicada divergente|gasto duplicado divergente|valor duplicado divergente)(?: em [a-z0-9_]+)?(?::.*)?$/.test(normalizado.toLowerCase())) return false;
  const tokensMetrica20 = normalizado.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
  if (tokensMetrica20.length >= 2 && tokensMetrica20.length <= 12
    && tokensMetrica20.some((token) => ['crm', 'cpa', 'cpc', 'cpm', 'ctr', 'roas', 'roi', 'ltv', 'cac'].includes(token))
    && tokensMetrica20.every((token) => ['crm', 'cpa', 'cpc', 'cpm', 'ctr', 'roas', 'roi', 'ltv', 'cac', 'gasto', 'receita', 'venda', 'vendas', 'lead', 'leads', 'clique', 'cliques', 'impressao', 'impressoes', 'conversao', 'conversoes', 'conversa', 'conversas', 'qualificado', 'qualificada', 'qualificados', 'qualificadas', 'confirmado', 'confirmada', 'dentro', 'fora', 'acima', 'abaixo', 'alvo', 'meta', 'teto', 'orcamento', 'saldo', 'conta', 'campanha', 'plataforma', 'e', 'ou', 'de', 'do', 'da', 'em', 'no', 'na', 'por', 'para', 'com', 'sem', 'hoje', 'agora', 'ontem', 'amanha', 'total', 'geral', 'medio', 'media', 'percentual', 'centavos', 'meses', 'dias', 'horas', 'valor', 'valores', 'taxa', 'taxas', 'margem', 'ticket', 'cliente', 'clientes', 'empresa', 'usuario', 'produto', 'anuncio', 'conjunto', 'origem', 'fonte', 'tipo', 'status'].includes(token))) return false;
  if (/^(?:dados|informacoes|detalhes|details|info|frase)\s+[a-z]+(?:ando|endo|indo)(?:\s+(?:a|em|ao|sobre|de|para))?\s+(?:pagamento|login|sessao|conta|banco|cartao|carteira|pix|senha|token)(?:\s+(?:expirado|expirada|revogado|usado|antigo|removido|inativo))?$/.test(normalizado)) return false;
  const variantes = [...new Set([
    normalizado,
    varianteLeetspeak(normalizado),
    variantePalavraSensivelEspacada(normalizado),
    varianteLeetspeak(variantePalavraSensivelEspacada(normalizado)),
    varianteRot13Invertido(normalizado),
    varianteRot13Invertido(variantePalavraSensivelEspacada(normalizado)),
  ])];
  for (const variante of variantes) {
    if (contemUrlComCredencial(variante)) return true;
    if (contemEmailComContextoPagamento(variante)) return true;
    if (contemSequenciaEspacadaCodigo(variante.toLowerCase())) return true;
    if (contemCombinacaoEstrutural(variante)) return true;
    if (contemCodigoSensivel(variante)) return true;
    if (contemPixComValor(variante, opcoes)) return true;
    if (contemConnectionString(variante)) return true;
    if (contemContextoCredencial(variante)) return true;
  }
  if (contemIdentificadorComplementoVolta20(normalizado)) return true;
  if (PADROES_SEGREDO_TEXTO.some((padrao) => padrao.test(texto) || padrao.test(normalizado))) return true;
  return contemTokenSolto(limparFormasProvadas(normalizado));
}

// Memoizacao pura, volta 23: mesmo texto e mesma opcao tem o
// mesmo veredito, cache limitado acelera wake, coletor e falso
// positivo sem afrouxar trava nenhuma.
const CACHE_TEXTO_SEGREDO23 = new Map();
function textoContemSegredo(valor, opcoes = {}) {
  const chaveCache = `${opcoes && opcoes.campoNumericoProvado ? '1' : '0'}:${String(valor || '')}`;
  if (CACHE_TEXTO_SEGREDO23.has(chaveCache)) return CACHE_TEXTO_SEGREDO23.get(chaveCache);
  const resultado = textoContemSegredoSemCache(valor, opcoes);
  if (CACHE_TEXTO_SEGREDO23.size >= 5000) CACHE_TEXTO_SEGREDO23.clear();
  CACHE_TEXTO_SEGREDO23.set(chaveCache, resultado);
  return resultado;
}

const CAMPOS_NUMERICOS_PROVADOS = new Set((
  'valorcentavos gasto gastocentavos gastototal valorusado valorusadobrl valorusador amountspent amountspentbrl costinbrl despesa despesas cost spend investimentototal totalinvestimento valortotalgasto adspend spendtotal totaladspend amountspenttotal totalamountspent investimento gastototalanuncios gastoanuncios valorgastototal valorinvestidototal mediaspend totalmediaspend adcosttotal totaladcost adcost custoanuncios investimentoanuncios mediacost advertisingspend advertisingcost campaignspend campaigncost amountspentads customidia gastomidia investimentomidia gastocampanha gastogeral valortotalinvestidoanuncios gastobrutocentavos gastoconsideradocentavos estornoprovadocentavos gastonegativosemprovacentavos receitacentavos impressoes impressions cliques clicks leads conversas conversasiniciadas messages conversasqualificadas qualificados qualified vendas sales compras purchases receita revenue receitacentavos frequencia frequency comentariosnegativos negativecomments valor value preco quantidade duracao duracaoms tempo latencia tamanho peso ocorrencias antes depois contagem total erros alertas severidade severity nivel level prioridade priority urgencia urgency criticidade importancia importance grau sev limiteporlote maxidsvistos minimoocorrencias ano mes dia hora timestamp ticketcentavos margempercentual retencaomeses taxafechamentopercentual taxaqualificacaopercentual percentualltgpparacac orcamentotestecentavos ctrpercentual cpccentavos cplcentavos custoporqualificadocentavos cpacentavos roas tetodiariocentavos tetoperiodocentavos saldocentavos saldominimocentavos gastosemconversaocentavos cpamaximocentavos cpaalvocentavos cplalvocentavos gastominimocentavos ajustepercentual cacmaximocentavos cpaatualcentavos cplmaximocentavos custoqualificadomaximocentavos gastonegativocentavos ltgpcentavos orcamentotestesugeridocentavos taxacliqueleadminimapercentual taxacliqueleadpercentual taxacliquequalificadopercentual taxageralpercentual taxapercentual tetocentavos conversoes conversao conversions conversion ctr cpc alcance reach taxaclique custoporclique custodosanuncios valorinvestidoemanuncios despesasanuncios despesaanuncios valorgastoanuncios costads costofads despesascomanuncios valorgastoemanuncios valorinvestidonosanuncios ctrmedio alcanceunico conversoesunicas totalconversions conversionrate impressoestotais cliquestotais leadstotais vendastotais conversoestotais alcancetotal despesastotaisanuncios gastopublicidade investimentopublicidade custopublicidade valorinvestidomidiapaga receitatotal revenuetotal valorconversaototal ticketmedio cliqueslink linkclicks reachunique uniquereach usuariosunicos sessoes sessoestotais pedidostotais pedidos faturamento faturamentototal totalreceita totalrevenue'
).split(' '));
// Campo de metrica numerica por conceito, volta 16: checkout_revenue
// e initiate_checkout com numero sao receita e funil, nao segredo
// so por checkout no nome. Nome so com token de metrica e valor
// numerico nao e chave com segredo, valor texto banana no mesmo
// campo continua bloqueando pela taxonomia. Instrumento forte,
// cvv, iban, routing, cpf, cnpj, rg e passaporte, com numero
// continua segredo, numero nao e estado.
const TOKENS_CAMPO_METRICA_NUMERICA = new Set((
  'receita revenue proceeds proceed signups signup registrations registration cadastros cadastro clicks cliques impressoes impressions views visualizacoes cents cent centavo centavos milli milliunits milliunit micro micros in checkout initiate initiated inicio begin start started comeco comecado funil funnel add view item content search conversao conversoes conversion conversions vendas venda sales sale pedidos pedido orders order compras compra purchases purchase pagamento pagamentos payment payments valor value amount total bruto bruta liquido liquida gross net income earnings basket cart carrinho cesta cpc cpm cpl cpa ctr gasto gastos cost spend impressoes cliques leads sessoes sessions sessao session usuarios users alcance reach frequencia frequency roas roi ticket margem margin lucro profit saldo balance cobranca billing faturamento ecommerce etapa stage evento event contagem count quantidade quantity taxa rate percentual percent duracao duration tempo time centavos quantia faturado faturada liquidado liquidada creditado creditada arrecadado arrecadada arrecadacao vendido vendida vendidos vendidas operating onsite offsite estimated partner publisher youtube ad ads media buying publicitario publicitaria aquisicao acquisition aplicado aplicada aplicacao aplicacoes numero number realizadas realizados realizado realizada compras pedidos fatura faturas boleto boletos de da do das dos em cliente clientes usuario usuarios ativo ativa ativos ativas sessions sessoes sessao session por per'
).split(' '));
function campoMetricaNumerica(chave, valor) {
  const numerico = typeof valor === 'number' && Number.isFinite(valor)
    || typeof valor === 'string' && /^-?\d+(?:[.,]\d+)?$/.test(valor.trim());
  if (!numerico) return false;
  const partes = partesChave(chave);
  if (partes.length === 1 && ['pensao', 'holerite', 'saldo', 'balance', 'salario', 'mortgage', 'honorarios', 'irpf', 'ocorrencias', 'ocorrencia', 'eventos', 'alertas', 'erros', 'total', 'contagem', 'quantidade', 'cliques', 'impressoes', 'leads', 'vendas', 'conversoes', 'alcance', 'receita', 'gasto', 'sessions', 'sessoes', 'usuarios', 'clientes', 'boleto', 'extrato', 'cobranca', 'checkout', 'billing', 'faturamento', 'signin', 'recibo', 'comprovante'].includes(partes[0])) return true;
  return partes.length >= 2 && partes.every((parte) => TOKENS_CAMPO_METRICA_NUMERICA.has(parte));
}
function campoInstrumentoForte(chave) {
  const partes = partesChave(chave);
  return partes.some((parte) => ['cvv', 'cvc', 'iban', 'swift', 'routing', 'cpf', 'cnpj', 'rg', 'cnh', 'puk', 'biometria', 'biometrias', 'fgts', 'inss', 'passaporte', 'passport', 'authorization', 'autorizacao', 'authentication', 'autenticacao', 'auth', 'ctps', 'pis', 'pasep', 'nis', 'nit', 'ssn', 'prontuario', 'prontuarios', 'carteirinha', 'carteirinhas', 'digitavel', 'digitaveis', 'nascimento', 'birth', 'renavam', 'placa', 'placas', 'chassi', 'imei', 'serial', 'inscricao', 'inscricoes', 'alvara', 'alvaras', 'ein', 'itin', 'voter', 'medicare', 'medicaid', 'matricula', 'apolice', 'apolices', 'laudo', 'laudos', 'atestado', 'crlv', 'vin'].includes(parte))
    || (partes.includes('receita') && partes.some((parte) => ['medica', 'medico'].includes(parte)))
    || (partes.includes('diagnostico') && partes.some((parte) => ['medico', 'medica', 'clinico', 'clinica'].includes(parte)))
    || (partes.includes('seguro') && partes.some((parte) => ['vida', 'saude', 'auto', 'residencial'].includes(parte)))
    || (partes.includes('das') && partes.includes('mei'))
    || (partes.includes('numero') && partes.includes('serie'))
    || (partes.includes('conta') && partes.includes('corrente'))
    || (partes.includes('titulo') && partes.includes('eleitor'))
    || (partes.includes('documento') && partes.includes('identidade'))
    || (partes.includes('nosso') && partes.includes('numero'))
    || (partes.includes('social') && partes.includes('security'))
    || (partes.some((parte) => ['driver', 'drivers', 'driving'].includes(parte))
      && partes.some((parte) => ['license', 'licence', 'licenca'].includes(parte)))
    || (partes.some((parte) => ['medical', 'health', 'patient'].includes(parte))
      && partes.includes('record'));
}
function estadoInstrumentoProvado(valor) {
  if (typeof valor === 'boolean') return true;
  if (typeof valor !== 'string') return false;
  const tokens = normalizarTexto(valor).split(/[^a-z0-9]+/).filter(Boolean);
  if (!tokens.length) return true;
  if (tokens.every((token) => estado22(token))) return true;
  const estado = new Set(['expirado', 'expirada', 'expirados', 'expiradas', 'revogado', 'revogada', 'invalido', 'invalida', 'usado', 'usada', 'antigo', 'antiga', 'removido', 'removida', 'inativo', 'inativa', 'cancelado', 'cancelada', 'vencido', 'vencida', 'expired', 'revoked', 'invalid', 'used', 'old', 'removed', 'inactive', 'cancelled', 'canceled', 'configurado', 'configurada', 'configurados', 'configuradas', 'ativo', 'ativa', 'ativos', 'ativas', 'confirmado', 'confirmada', 'aprovado', 'aprovada', 'atualizado', 'atualizada', 'registrado', 'registrada', 'disponivel', 'operacional', 'normal', 'pronto', 'pronta', 'valido', 'valida', 'assinado', 'assinada', 'cadastrado', 'cadastrada', 'enviado', 'enviada', 'recebido', 'recebida', 'solicitado', 'solicitada', 'gerado', 'gerada', 'criado', 'criada', 'renovado', 'renovada', 'trocado', 'trocada', 'definido', 'definida', 'verificado', 'verificada', 'validado', 'validada', 'aceito', 'aceita', 'processado', 'processada', 'concluido', 'concluida', 'pendente', 'aguardando', 'liberado', 'liberada', 'resolvido', 'resolvida', 'corrigido', 'corrigida', 'presente', 'ausente', 'forte', 'segura', 'novo', 'nova']);
  return tokens.every((token) => estado.has(token));
}
function campoNumericoProvado(compacta) {
  // So campo numerico do dominio provado exato libera agrupado,
  // volta 5: campo inventado com centavos ou percentual no nome nao
  // libera sequencia de digitos agrupada.
  return CAMPOS_NUMERICOS_PROVADOS.has(compacta);
}
function estadoCodigoProvado(valor) {
  if (typeof valor === 'boolean') return true;
  if (typeof valor !== 'string') return false;
  const tokens = normalizarTexto(valor).split(/[^a-z0-9]+/).filter(Boolean);
  if (!tokens.length) return true;
  const estado = new Set((
    'ok sim nao nenhum nenhuma fora dentro expirado expirada vencido vencida configurado configurada invalido invalida revogado revogada ausente presente ativo ativa enviado enviada recebido recebida solicitado solicitada gerado gerada criado criada trocado trocada definido definida cadastrado cadastrada aprovado aprovada assinado assinada atualizado atualizada renovado renovada confirmado confirmada validado validada verificado verificada aceito aceita processado processada concluido concluida completed disponivel funcionando operacional normal pronto pronta valido valida forte fraca segura novo nova atual pendente aguardando liberado liberada resolvido resolvida corrigido corrigida sanado sanada superado superada negado negada descartado descartada desbloqueado desbloqueada autorizado autorizada pago paga operante rodando acessivel carregado carregada portal equipe ajuda google email conta cliente usuario pagamento risco humano alto alta baixo baixa medio media moderado moderada removido removida removidos removidas excluido excluida apagado apagada recomendada recomendado usado usada usados usadas inativo inativa inativos inativas desativado desativada bloqueado bloqueada suspenso suspensa cancelado cancelada encerrado encerrada utilizado utilizada consumido consumida antigo antiga expired revoked removed inactive used old cancelled canceled expired revoked removed inactive used old pending approved confirmed'
  ).split(' '));
  const ligacao = new Set(['de', 'do', 'da', 'para', 'e', 'o', 'a', 'com', 'em', 'no', 'na', 'ao']);
  return tokens.every((token) => estado.has(token) || ligacao.has(token));
}
// Campo com conceito sensivel da taxonomia, volta 15: cobranca,
// checkout, billing, faturamento, signin, boleto e extrato, simples
// ou composto, com valor texto que nao e estado conhecido bloqueia.
// Valor numerico de metrica e estado conhecido passam, URL limpa
// provada passa e URL suja bloqueia pela varredura de texto.
function chaveTaxonomiaSensivel(chave) {
  const partes = partesChave(chave);
  return partes.some((parte) => conceitoSensivelToken(parte))
    || (partes.includes('conta') && partes.includes('corrente'))
    || (partes.includes('titulo') && partes.includes('eleitor'))
    || (partes.includes('documento') && partes.includes('identidade'))
    || (partes.includes('nosso') && partes.includes('numero'))
    || (partes.includes('social') && partes.includes('security'))
    || (partes.some((parte) => ['medical', 'health', 'patient'].includes(parte))
      && partes.includes('record'));
}
function chaveCodigoSensivel(chave) {
  const partes = partesChave(chave);
  const compacta = chaveCompacta(chave);
  if (['codigocampanha', 'campanhacodigo', 'campaigncode', 'codigoproduto', 'produtocodigo', 'productcode', 'codigorastreio', 'rastreiocodigo', 'trackingcode', 'codigopostal', 'postalcode', 'codigohttp', 'httpcode', 'statuscode', 'codigoresposta', 'responsecode'].includes(compacta)) return false;
  if (partes.includes('acesso') && partes.some((parte) => ['temporario', 'temporaria'].includes(parte))) return true;
  if (partes.some((parte) => ['chave', 'chaves'].includes(parte))
    && partes.some((parte) => ['seguranca', 'temporaria', 'temporario', 'temporarias', 'unica', 'unico', 'acesso', 'secreta', 'secreto', 'mestra', 'descartavel', 'entrada', 'liberacao', 'privada', 'privado', 'privadas', 'privados', 'private'].includes(parte))) return true;
  // Campo cabeca de credencial com qualificador, volta 12:
  // chavePrivada, tokenAcesso e senhaTemporaria com estado comum
  // como expirado passa, com valor bloqueia pela mesma regra.
  if (partes.some((parte) => ['token', 'tokens', 'senha', 'senhas', 'password', 'passwords', 'codigo', 'codigos', 'code', 'codes', 'credencial', 'credenciais', 'segredo', 'segredos', 'secret', 'secrets'].includes(parte))
    && partes.some((parte) => ['acesso', 'access', 'temporario', 'temporaria', 'temporarios', 'temporarias', 'privado', 'privada', 'privados', 'privadas', 'private', 'secreto', 'secreta', 'unico', 'unica', 'descartavel', 'descartaveis', 'efemero', 'efemera', 'provisorio', 'provisoria', 'passageiro', 'passageira', 'perecivel', 'pereciveis', 'volatil', 'volateis', 'transitorio', 'transitoria', 'momentaneo', 'momentanea', 'fugaz', 'fugazes', 'expiravel', 'expiraveis', 'fugidio', 'fugidia', 'interino', 'interina', 'expiring', 'transient', 'momentary', 'fleeting', 'perishable', 'volatile', 'recuperacao', 'redefinicao', 'login', 'auth', 'seguranca'].includes(parte))) return true;
  if (partes.some((parte) => ['palavra', 'palavras'].includes(parte))
    && partes.some((parte) => ['passe', 'entrada', 'secreta', 'secretas'].includes(parte))) return true;
  if (partes.some((parte) => ['segredo', 'segredos'].includes(parte))) return true;
  if (partes.some((parte) => ['frase', 'frases'].includes(parte))
    && partes.some((parte) => ['secreta', 'secretas', 'recuperacao'].includes(parte))) return true;
  if (partes.includes('backup') && partes.some((parte) => ['code', 'codes', 'codigo', 'codigos'].includes(parte))) return true;
  if (partes.some((parte) => ['recovery', 'public', 'private'].includes(parte))
    && partes.some((parte) => ['key', 'keys', 'chave', 'chaves'].includes(parte))) return true;
  if (partes.some((parte) => ['credencial', 'credenciais'].includes(parte))
    && partes.some((parte) => ['temporaria', 'temporarias', 'temporario'].includes(parte))) return true;
  if (partes.includes('dados') && partes.some((parte) => ['login', 'acesso'].includes(parte))) return true;
  if (partes.some((parte) => ['cookie', 'cookies'].includes(parte))
    && partes.some((parte) => ['sessao', 'session'].includes(parte))) return true;
  if (partes.some((parte) => ['certificado', 'certificados'].includes(parte))
    && partes.some((parte) => ['privado', 'privados', 'digital', 'digitais'].includes(parte))) return true;
  // Campo de segredo da volta 9: magic_link, link_magico,
  // link_recuperacao, id_sessao, dados_bancarios, dados_cartao e
  // frase_semente com valor bloqueiam, estado comum sem valor passa
  // pela mesma excecao de autenticacoes da volta 8.
  if (partes.some((parte) => ['magic', 'magico', 'magica', 'magicos', 'magicas', 'semente', 'sessao', 'bancario', 'bancarios', 'bancaria', 'bancarias', 'cartao', 'cartoes', 'wallet', 'certificate', 'certificates', 'license', 'licence', 'deploy', 'seed', 'seeds', 'mnemonic', 'mnemonics'].includes(parte))) return true;
  if (partes.some((parte) => ['link', 'links'].includes(parte))
    && partes.some((parte) => ['recuperacao', 'redefinicao', 'convite', 'ativacao', 'confirmacao', 'verificacao', 'acesso', 'login', 'senha'].includes(parte))) return true;
  if (partes.some((parte) => ['frase', 'frases', 'phrase', 'phrases', 'palavra', 'palavras'].includes(parte))
    && partes.some((parte) => ['backup', 'recovery', 'recuperacao', 'seed', 'mnemonic'].includes(parte))) return true;
  if (partes.includes('login')
    && partes.some((parte) => ['details', 'detail', 'info', 'information', 'informacoes', 'informacao', 'detalhes', 'detalhe', 'dados'].includes(parte))) return true;
  if (partes.some((parte) => ['cabecalho', 'cabecalhos', 'header'].includes(parte))
    && partes.some((parte) => ['autorizacao', 'authorization', 'auth'].includes(parte))) return true;
  if (partes.some((parte) => ['bank', 'card'].includes(parte))
    && partes.some((parte) => ['details', 'detail', 'info', 'data', 'dados'].includes(parte))) return true;
  if (['magiclink', 'linkmagico', 'linkrecuperacao', 'linkredefinicao', 'linkconvite', 'linkativacao', 'seedphrase', 'recoveryphrase', 'mnemonicphrase', 'backupphrase', 'frasesemente', 'palavrasrecuperacao', 'logindetails', 'logininfo', 'informacoeslogin', 'detalheslogin', 'privatecertificate', 'signingcertificate', 'encryptioncertificate', 'serviceaccountkey', 'accountkey', 'deploykey', 'licensekey', 'activationkey', 'sharedkey', 'idsessao', 'identificadorsessao', 'cabecalhoautorizacao', 'authorizationheader', 'dadosbancarios', 'dadoscartao', 'walletseed'].includes(compacta)) return true;
  // Campo estrutural, volta 10 e 11: cabeca e qualificador em
  // qualquer ordem no nome do campo bloqueiam com valor, estado
  // comum sem valor passa. Plural links e acessos, camelCase
  // linkTemporario e colado linktemporario sao o mesmo par.
  const partesEstruturais = [...partes];
  if (partes.includes('one') && partes.includes('time')) partesEstruturais.push('onetime');
  if (partes.includes('sign') && partes.includes('in')) partesEstruturais.push('signin');
  if (partes.includes('sign') && partes.includes('up')) partesEstruturais.push('signup');
  // Campo de duracao curta, volta 13: linkCurtaDuracao,
  // urlValidadeCurta e shortLivedLink sao o mesmo par descartavel.
  if (partes.includes('curta') && partes.includes('duracao')) partesEstruturais.push('curtaduracao');
  if (partes.includes('validade') && partes.includes('curta')) partesEstruturais.push('validadecurta');
  if (partes.includes('validade') && partes.includes('limitada')) partesEstruturais.push('validadelimitada');
  if (partes.includes('short') && partes.includes('lived')) partesEstruturais.push('shortlived');
  if (partes.includes('time') && partes.includes('limited')) partesEstruturais.push('timelimited');
  if (partes.includes('limited') && partes.includes('time')) partesEstruturais.push('limitedtime');
  // Campo composto com cabeca de link, volta 14: linkBreve,
  // breveLink, linkCurtoPrazo, urlRelampago, shortTermLink,
  // link_breve e acessoBreve sao cabeca link, url, endereco ou
  // acesso com qualquer qualificador. Valor que nao e estado
  // conhecido bloqueia, estado expirado passa em qualquer
  // cabeca, sem depender do sinonimo do qualificador e sem
  // assimetria entre acesso e link. Excecao publica estreita:
  // valor em URL limpa provada passa em contemSegredo.
  if (partes.length >= 2
    && !partes.some((parte) => ['cliques', 'clique', 'click', 'clicks', 'impressoes', 'leads', 'conversas', 'vendas', 'pedidos', 'usuarios', 'sessoes', 'visualizacoes', 'engajamentos', 'interacoes', 'reacoes', 'comentarios', 'compartilhamentos', 'salvamentos', 'curtidas', 'seguidores', 'inscritos', 'assinantes', 'downloads', 'instalacoes', 'cadastros', 'agendamentos', 'reservas', 'matriculas', 'participantes', 'visitantes', 'reproducoes'].includes(parte))
    && partes.some((parte) => ['link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'address', 'acesso', 'acessos', 'access'].includes(parte))) return true;
  const temParEstrutural = GRUPOS_ESTRUTURAIS_SEGREDO.some(([ladoA, ladoB]) =>
    partesEstruturais.some((parte) => ladoA.includes(parte))
    && partesEstruturais.some((parte) => ladoB.includes(parte)));
  if (temParEstrutural) return true;
  return partes.some((parte) => ['code', 'codes', 'codigo', 'codigos', 'autenticador', 'authenticator', 'fator', 'factor', 'verificacao', 'verification', 'confirmacao', 'confirmation', 'acesso', 'access', 'verificador', 'validador', 'cupom', 'cupons', 'voucher', 'vouchers', 'passe', 'secreta', 'secretas', 'secreto', 'security', 'phrase', 'secret', 'word', 'passkey', 'passkeys', 'auth', 'senhas', 'tokens', 'passwords', 'pins', 'pin', 'otps', 'otp', 'keys', 'credenciais', 'credencial', 'credentials', 'credential', 'autenticacao', 'autenticacoes', 'authentication', 'authentications', 'secrets', 'segredos', 'jwt', 'jwts', 'ssh', 'signing', 'encryption'].includes(parte));
}

// Nome de campo estrutural sem valor no proprio nome, volta 10:
// acesso_link e url_recuperacao sao so cabeca e qualificador, sem
// token extra. Com estado comum no valor passa, com valor bloqueia
// pela regra do campo. Nome com token extra, como token_banana,
// nao entra nesta excecao.
function chaveEstruturalSemValor(chave) {
  if (!chaveCodigoSensivel(chave)) return false;
  const vocabulario = new Set([
    ...VOCABULARIO_ESTRUTURAL_COLADO,
    'para', 'of', 'the', 'for', 'em', 'uso', 'use', 'curta', 'duracao', 'validade', 'limitada', 'short', 'lived', 'limited', 'time',
    'token', 'tokens', 'senha', 'senhas', 'password', 'passwords',
    'chave', 'chaves', 'codigo', 'codigos', 'code', 'codes',
    'credencial', 'credenciais', 'segredo', 'segredos', 'secret',
    'secrets', 'private', 'seguranca', 'mestra', 'ssh', 'digital',
    'digitais', 'assinatura', 'assinaturas', 'refresh', 'session',
    'sessao', 'cookie', 'cookies', 'public', 'api', 'access',
    'master', 'recovery', 'security', 'signing', 'encryption',
    'auth', 'bearer', 'certificate', 'certificado', 'certificados',
  ]);
  const partes = partesChave(chave);
  if (partes.length >= 2 && partes.every((parte) => vocabulario.has(parte))) return true;
  // Nome composto so de cabeca e qualificador, volta 14:
  // linkBreve, acessoBreve e urlRelampago nao tem token extra no
  // nome. Com estado comum no valor passa, com valor bloqueia
  // pela regra do campo composto acima.
  return partes.length >= 2
    && partes.some((parte) => ['link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'address', 'acesso', 'acessos', 'access'].includes(parte));
}

// Segredo em qualquer campo, caminho e profundidade, 18/12/2026: array
// nao transforma indice em campo, entao o estado do wake aceita o
// proprio id gerado, mas elemento com segredo bloqueia igual. Campo de
// nome, id, data, URL e utm so aceita a forma provada da categoria.
// Telefone, email e cnpj so passam no campo proprio e na forma exata.
// Profundidade ou ciclo fora do provado bloqueia, nunca dorme.
function valorCampoFormaProvada(compacta, valor) {
  if (valor === '' || valor === null || valor === undefined) return true;
  if (typeof valor !== 'string') return null;
  if (CAMPOS_NOME_SLUG.has(compacta)) {
    // Pontuacao de fim de frase nao muda o nome, volta 12:
    // decisao nenhumas. nao e segredo, e o wake julga o sinal.
    const limpo = valor.trim().replace(/^[([{<"']+|[)\]}>"',.;:!?]+$/g, '');
    return Boolean(limpo) && (nomeProvado(limpo) || slugProvado(limpo));
  }
  if (compacta === 'aprovacaoid') return /^aprovacao_[a-f0-9]{16}$/.test(valor.trim());
  if (CAMPOS_ID_PROVADO.has(compacta)) return idProvado(valor);
  if (CAMPOS_URL_PROVADA.has(compacta)) return urlLimpaProvada(valor) || slugProvado(valor);
  if (CAMPOS_UTM_SLUG.has(compacta)) return segmentoUrlProvado(valor, 'query');
  if (compacta === 'telefone' || compacta === 'whatsapp') return telefoneProvado(valor);
  if (['email', 'contatoemail', 'emailcontato', 'emailcliente', 'clienteemail', 'emailusuario', 'usuarioemail'].includes(compacta)) return emailLimpo(valor);
  if (compacta === 'impressoesvistas') return /^[a-z0-9_-]{1,80}\|[a-f0-9]{16}$/i.test(valor);
  // Premissa invalida da calculadora, volta 17: texto interno na
  // forma exata campo fora da faixa provada com limites numericos
  // nao e segredo, limite longo e o maximo seguro do calculo.
  if (compacta === 'premissasinvalidas') {
    return /^[a-z_]+: fora da faixa provada de (?:mais de )?\d+ a \d+$/.test(valor.trim());
  }
  if (compacta === 'cnpj') return cnpjProvado(valor);
  if (['codigocampanha', 'campanhacodigo', 'campaigncode'].includes(compacta)) {
    return /^(?:19|20)\d{2}$/.test(valor.trim()) || /^[a-z]+(?:[-_][a-z]+)*\d{2,4}$/i.test(valor.trim());
  }
  if (['codigoproduto', 'produtocodigo', 'productcode', 'sku', 'codigopeca', 'pecacodigo', 'codigoitem', 'itemcodigo', 'codigomodelo', 'modelocodigo', 'codigocategoria', 'categoriacodigo', 'pontoentregacodigo', 'codigopontoentrega', 'deliverypointcode', 'codigoponto', 'pontocodigo'].includes(compacta)) {
    return /^[a-z0-9][a-z0-9_-]{0,30}$/i.test(valor.trim()) || segmentoUrlProvado(valor.trim(), 'query');
  }
  if (['codigorastreio', 'rastreiocodigo', 'trackingcode'].includes(compacta)) {
    const limpo = valor.trim();
    return /^\d{1,13}$/.test(limpo)
      || (/^[a-z0-9]{4,13}$/i.test(limpo) && /\d/.test(limpo))
      || segmentoUrlProvado(limpo, 'query');
  }
  if (['codigopostal', 'postalcode'].includes(compacta)) return /^\d{5}-?\d{3}$/.test(valor.trim());
  if (['codigohttp', 'httpcode', 'statuscode', 'codigoresposta', 'responsecode'].includes(compacta)) {
    return /^\d{3}$/.test(valor.trim()) && Number(valor.trim()) >= 100 && Number(valor.trim()) <= 599;
  }
  if (compacta === 'sandbox' || compacta === 'arquivo') {
    return valor.split('/').every((parte) => parte === '' || parte === '.' || parte === '..'
      || slugProvado(parte) || /^[a-z]+_[a-f0-9]{16}\.json$/.test(parte)
      || segmentoCaminhoProvado(parte));
  }
  return null;
}

// Email em campo provado, volta 5: so passa objeto so de contato
// provado, sem nenhum irmao fora da allowlist de contato. Fatura,
// estorno, saque, parcela, mensalidade, comissao, salario, despesa,
// lucro, investimento, emprestimo, credito, debito, juros, multa,
// vencimento, contrato, proposta, nota fiscal, pagador, remetente,
// sacado, cedente, devedor, contratante, representante, afiliado,
// vendedor, comprador, dono, socio, parceiro, lead, documento e
// endereco como irmao bloqueiam, e motivo fora da frase de contato
// provada, como cliente, Maria, contato loja, para receber, estornar
// e sacar, bloqueia igual. Allowlist e campo mais valor provado.
const CHAVES_EMAIL_PROVADO = new Set([
  'email', 'contatoemail', 'emailcontato', 'emailcliente', 'clienteemail',
  'emailusuario', 'usuarioemail',
]);
function entradaContatoProvada(chave, valor, profundidade = 0) {
  if (valor === undefined) return true;
  if (profundidade > 12) return false;
  const compacta = chaveCompacta(chave || '');
  if (CHAVES_EMAIL_PROVADO.has(compacta)) {
    return typeof valor === 'string' && emailLimpo(valor);
  }
  if (['telefone', 'whatsapp', 'celular'].includes(compacta)) {
    return (typeof valor === 'string' && telefoneProvado(valor))
      || (typeof valor === 'number' && /^(?:55)?\d{10,11}$/.test(String(Math.trunc(Math.abs(valor)))));
  }
  if (['contato', 'contatos'].includes(compacta)) {
    if (Array.isArray(valor)) {
      return valor.every((item) => item && typeof item === 'object' && !Array.isArray(item)
        && Object.entries(item).every(([c, v]) => entradaContatoProvada(c, v, profundidade + 1)));
    }
    if (valor && typeof valor === 'object') {
      return Object.entries(valor).every(([c, v]) => entradaContatoProvada(c, v, profundidade + 1));
    }
    return typeof valor === 'string'
      && ['registrado', 'contato registrado', 'retorno'].includes(normalizarTexto(valor));
  }
  if (compacta === 'decisao') {
    return typeof valor === 'string'
      && ['manter', 'registrar', 'registrado', 'contato', 'ok'].includes(normalizarTexto(valor));
  }
  if (compacta === 'motivo') {
    return typeof valor === 'string' && [
      'contato registrado', 'contato', 'registrado', 'retorno',
      'contato para retorno', 'email de contato registrado',
      'contato registrado para retorno',
    ].includes(normalizarTexto(valor));
  }
  if (compacta === 'canal') {
    return typeof valor === 'string'
      && ['email', 'contato', 'telefone', 'whatsapp'].includes(normalizarTexto(valor));
  }
  if (compacta === 'tipo') {
    return typeof valor === 'string'
      && ['contato', 'email', 'telefone'].includes(normalizarTexto(valor));
  }
  if (['origem', 'fonte'].includes(compacta)) {
    return typeof valor === 'string'
      && ['contato', 'email'].includes(normalizarTexto(valor));
  }
  return false;
}
function paiContatoProvado(campoPai) {
  return ['', 'contato', 'contatos'].includes(campoPai || '');
}


// Campo de dinheiro plausivel e campo com valor, volta 26:
// taxes collected, imposto recolhido, valor liquido, limite
// mensal cartao e contribuicao amount com numero sao campo de
// dinheiro por cabeca e qualificador, nunca erro de segredo.
// Cabeca desconhecida com valor forte no valor, penhora banana
// e mandado com numero, bloqueia igual ao texto. Campo de nome,
// metrica e objeto comum continua provado pelas regras antigas.
function campoDinheiroPlausivel26(chave, valor) {
  const numerico = (typeof valor === 'number' && Number.isFinite(valor))
    || (typeof valor === 'string' && /^-?\d+(?:[.,]\d+)?%?$/.test(valor.trim()));
  if (!numerico) return false;
  const partes = partesChave(chave);
  if (!partes.length || partes.length > 5) return false;
  if (partes.some((parte) => ['cpf', 'cnpj', 'rg', 'cnh', 'cvv', 'cvc', 'iban', 'senha', 'password', 'token', 'chave', 'key', 'secret', 'segredo', 'credencial', 'login', 'auth', 'pin', 'otp', 'biometria', 'passaporte', 'passport', 'matricula', 'apolice', 'prontuario', 'renavam', 'placa', 'chassi', 'imei', 'serial', 'medica', 'medico', 'laudo', 'diagnostico', 'sinistro', 'iptu', 'ipva', 'consorcio', 'reservista', 'id', 'account', 'number', 'numero', 'card', 'plan', 'guia', 'escritura', 'licenciamento', 'hidrometro', 'medidor', 'tenant', 'borrower', 'locatario', 'mutuario', 'cadastro', 'imobiliario', 'recolhimento', 'imovel', 'veiculo', 'convenio', 'ficha', 'cadastral', 'subscriber', 'guarantor', 'policyholder', 'beneficiary', 'custody', 'dependente', 'assinante', 'titular', 'mortgage', 'pension', 'health'].includes(parte))) return false;
  const cabecas26 = new Set(['tax', 'taxes', 'imposto', 'impostos', 'tributo', 'tributos', 'contribuicao', 'contribuicoes', 'contribution', 'contributions', 'valor', 'valores', 'amount', 'amounts', 'value', 'values', 'montante', 'quantia', 'limite', 'limites', 'limit', 'limits', 'saldo', 'saldos', 'balance', 'balances', 'pagamento', 'pagamentos', 'payment', 'payments', 'receita', 'receitas', 'revenue', 'revenues', 'gasto', 'gastos', 'custo', 'custos', 'despesa', 'despesas', 'investimento', 'investimentos', 'fee', 'fees', 'taxa', 'taxas', 'tarifa', 'tarifas', 'comissao', 'comissoes', 'commission', 'commissions', 'reembolso', 'reembolsos', 'refund', 'refunds', 'payout', 'payouts', 'repasse', 'repasses', 'saque', 'saques', 'withdrawal', 'withdrawals', 'deposito', 'depositos', 'deposit', 'deposits', 'bonus', 'cashback', 'fatura', 'faturas', 'invoice', 'invoices', 'assinatura', 'assinaturas', 'subscription', 'subscriptions', 'pix', 'boleto', 'boletos', 'cartao', 'cartoes', 'card', 'cards', 'credito', 'creditos', 'debito', 'debitos', 'juros', 'multa', 'multas', 'desconto', 'descontos', 'preco', 'precos', 'price', 'prices', 'ticket', 'margem', 'lucro', 'profit', 'salario', 'salarios', 'salary', 'aluguel', 'rent', 'chargeback', 'estorno', 'estornos', 'transferencia', 'transferencias', 'transfer', 'transfers', 'compensacao', 'compensation', 'dividendo', 'dividend', 'royalty', 'royalties', 'subsidio', 'subsidy', 'doacao', 'donation', 'allowance', 'stipend', 'income', 'earnings', 'cost', 'costs', 'expense', 'expenses', 'spend', 'spent', 'budget', 'verba', 'investment', 'funds', 'quantity', 'quantidade', 'count', 'contagem', 'total', 'totais', 'transactions', 'transaction', 'transacoes', 'sales', 'sessions', 'sessoes', 'users', 'usuarios', 'followers', 'seguidores', 'reach', 'alcance', 'frequency', 'frequencia', 'rate', 'percent', 'ctr', 'cpc', 'cpm', 'cpl', 'cpa', 'roas', 'conversion', 'conversions', 'conversao', 'conversoes', 'leads', 'cliques', 'clicks', 'impressoes', 'impressions', 'views', 'visualizacoes', 'sign', 'ups', 'items', 'itens', 'orders', 'pedidos', 'downloads', 'acessos', 'visits', 'visitas', 'checkout', 'initiate', 'despesas', 'arrecadacao', 'qtd', 'engajamentos', 'engajamento', 'engagement', 'interacoes', 'reacoes', 'curtidas', 'comentarios', 'compartilhamentos', 'salvamentos', 'faturamento', 'vendas', 'venda', 'pedidos', 'usuarios', 'sessoes', 'cliques', 'impressoes', 'leads', 'conversoes', 'alcance', 'ticket', 'margem', 'lucro', 'usuarios', 'assinantes', 'inscritos', 'seguidores', 'downloads', 'acessos', 'visitas', 'visitantes', 'compras', 'conversas', 'qualificados', 'dislikes', 'likes', 'shares', 'subscribers', 'followers', 'views', 'watch', 'time', 'bounce', 'retencao', 'retention', 'churn', 'mrr', 'arr', 'roi', 'retorno', 'duracao', 'tempo', 'orcamento', 'orcamentos', 'conclusoes', 'conclusao', 'video', 'videos', 'starts', 'start', 'thruplay', 'thruplays', 'gained', 'unique', 'visitors', 'visitor', 'operacional', 'financeira', 'financeiro', 'comercial', 'mensal', 'liquido', 'liquida', 'bruto', 'bruta', 'total', 'totais', 'clientes', 'cliente', 'cobranca', 'billing', 'checkout', 'faturamento', 'boleto', 'extrato', 'recibo', 'comprovante', 'credito', 'debito', 'signin', 'signup', 'invoice', 'statement', 'receipt', 'charge', 'pensao', 'holerite', 'salario', 'mortgage', 'honorarios', 'irpf', 'units', 'unit', 'sold', 'purchased', 'qtd', 'expenditure', 'expenditures', 'outlay', 'outlays', 'disbursement', 'disbursements', 'desembolso', 'desembolsos', 'spending', 'signups', 'signup', 'registrations', 'cadastros', 'visitor', 'download', 'install', 'follower', 'subscriber', 'viewer', 'user', 'customer', 'member', 'participant', 'play', 'session', 'reach', 'discount', 'desconto', 'wallet', 'available', 'credit', 'debit', 'through', 'mille', 'acquisition', 'return', 'ad']);
  const qualificadores26 = new Set(['collected', 'recolhido', 'recolhida', 'recolhidos', 'recolhidas', 'pago', 'paga', 'pagos', 'pagas', 'paid', 'recebido', 'recebida', 'recebidos', 'recebidas', 'received', 'liquido', 'liquida', 'bruto', 'bruta', 'net', 'gross', 'mensal', 'mensais', 'diario', 'diaria', 'anual', 'anuais', 'semanal', 'semanais', 'monthly', 'daily', 'annual', 'weekly', 'total', 'totais', 'parcial', 'parciais', 'integral', 'integrais', 'pendente', 'pendentes', 'pending', 'aprovado', 'aprovada', 'approved', 'confirmado', 'confirmada', 'confirmed', 'disponivel', 'available', 'restante', 'remaining', 'atual', 'current', 'bloqueado', 'blocked', 'congelado', 'frozen', 'prepago', 'prepaid', 'bonus', 'credito', 'debito', 'caixa', 'cash', 'banco', 'bank', 'carteira', 'wallet', 'conta', 'account', 'fundos', 'funds', 'gasto', 'spending', 'compra', 'purchase', 'saque', 'withdrawal', 'cartao', 'card', 'cheque', 'especial', 'overdraft', 'withheld', 'deducted', 'charged', 'applied', 'due', 'owed', 'payable', 'receivable', 'refunded', 'settled', 'cleared', 'processed', 'outstanding', 'geral', 'acumulado', 'acumulada', 'recorrente', 'recorrentes', 'tributaria', 'tributario', 'social', 'previdenciaria', 'previdenciario', 'inss', 'pis', 'cofins', 'icms', 'iss', 'irpf', 'darf', 'vat', 'iva', 'centavos', 'cents', 'centavo', 'cent', 'micros', 'micro', 'milli', 'de', 'do', 'da', 'dos', 'das', 'of', 'in', 'em', 'por', 'per', 'cliente', 'clientes', 'customer', 'customers', 'fornecedor', 'fornecedores', 'supplier', 'suppliers', 'entrada', 'entradas', 'saida', 'saidas', 'incoming', 'outgoing', 'withheld', 'retido', 'retida', 'retidos', 'retidas', 'deducted', 'descontado', 'descontada', 'charged', 'cobrado', 'cobrada', 'applied', 'aplicado', 'aplicada', 'due', 'owed', 'payable', 'receivable', 'vencido', 'vencida', 'settled', 'liquidado', 'liquidada', 'cleared', 'processed', 'processado', 'processada', 'tributaria', 'tributario', 'social', 'previdenciaria', 'previdenciario', 'doado', 'doada', 'donated', 'creditado', 'creditada', 'credited', 'debitado', 'debitada', 'debited', 'enviado', 'enviada', 'sent', 'sacado', 'sacada', 'withdrawn', 'desembolsado', 'desembolsada', 'disbursed', 'repassado', 'repassada', 'arrecadado', 'arrecadada', 'captado', 'captada', 'depositado', 'depositada', 'deposited', 'rate', 'rates', 'percent', 'percentage', 'percentual', 'percentuais', 'medio', 'media', 'average', 'unitario', 'unitaria', 'por', 'per']);
  const instrumentoForte26 = new Set(['cpf', 'cnpj', 'rg', 'cnh', 'cvv', 'iban', 'senha', 'token', 'chave', 'secret', 'credencial', 'login', 'auth', 'pin', 'otp', 'biometria', 'passaporte', 'matricula', 'apolice', 'prontuario', 'renavam', 'placa', 'chassi', 'imei', 'serial']);
  return partes.some((parte) => cabecas26.has(parte))
    && !partes.some((parte) => instrumentoForte26.has(parte));
}
function campoValorIdentificador26(chave, valor) {
  if (valor === undefined || valor === null || valor === '' || valor === false) return false;
  if (typeof valor === 'string' && ['expirado', 'expirada', 'vencido', 'vencida', 'cancelado', 'cancelada', 'suspenso', 'suspensa', 'arquivado', 'arquivada', 'inativo', 'inativa', 'expired', 'cancelled', 'canceled', 'suspended'].includes(normalizarTexto(valor))) return false;
  if (typeof valor !== 'string' && typeof valor !== 'number') return false;
  const compacta = chaveCompacta(chave);
  if (CAMPOS_NOME_SLUG.has(compacta) || CAMPOS_PROVADOS.has(compacta)
    || CAMPOS_ID_PROVADO.has(compacta) || CAMPOS_URL_PROVADA.has(compacta)) return false;
  const partes = partesChave(chave);
  const cabecasBenignas26 = new Set(['nome', 'name', 'titulo', 'title', 'cidade', 'city', 'estado', 'state', 'pais', 'country', 'produto', 'product', 'categoria', 'category', 'marca', 'brand', 'modelo', 'model', 'cor', 'color', 'tamanho', 'size', 'descricao', 'description', 'observacao', 'mensagem', 'message', 'texto', 'text', 'detalhe', 'resumo', 'summary', 'assunto', 'subject', 'canal', 'channel', 'origem', 'source', 'fonte', 'plataforma', 'platform', 'regiao', 'region', 'dispositivo', 'device', 'navegador', 'browser', 'idioma', 'language', 'metodo', 'method', 'ambiente', 'environment', 'tipo', 'type', 'status', 'situacao', 'resultado', 'result', 'evento', 'event', 'quantidade', 'quantity', 'total', 'contagem', 'count', 'numero', 'number', 'idade', 'age', 'peso', 'weight', 'altura', 'height', 'duracao', 'duration', 'tempo', 'time', 'ocorrencias', 'eventos', 'alertas', 'erros', 'cliques', 'impressoes', 'leads', 'vendas', 'conversoes', 'alcance', 'sessoes', 'usuarios', 'clientes', 'turno', 'periodo', 'horario', 'equipe', 'setor', 'unidade', 'filial', 'departamento', 'area', 'gravidade', 'nivel', 'grau', 'severidade', 'severity', 'prioridade', 'priority', 'urgencia', 'urgency']);
  if (partes.length === 1 && cabecasBenignas26.has(partes[0])) return false;
  if ((typeof valor === 'number' || (typeof valor === 'string' && /^-?\d+(?:[.,]\d+)?%?$/.test(valor.trim()))) && partes.length >= 2
    && !partes.some((parte) => ['penhora', 'mandado', 'senha', 'token', 'pix', 'codigo', 'chave', 'conta', 'cartao', 'cpf', 'cnpj', 'rg', 'cnh', 'cvv', 'iban', 'otp', 'login', 'credencial', 'passaporte', 'matricula', 'apolice', 'prontuario', 'renavam', 'placa', 'chassi', 'imei', 'serial', 'ficha', 'sinistro', 'iptu', 'ipva', 'consorcio', 'reservista'].includes(parte))) return false;
  const combinado = `${partes.join(' ')} ${String(valor)}`;
  return analiseVolta26(combinado) === true;
}
function contemSegredo(obj, caminho = '', profundidade = 0, vistos = new WeakSet(), campoPai = '', contextoEmailHerdado = false) {
  if (typeof obj === 'string') {
    const forma = valorCampoFormaProvada(campoPai, obj);
    if (forma === true) return null;
    if (forma === false) return caminho || 'valor';
    return textoContemSegredo(obj, { campoNumericoProvado: campoNumericoProvado(campoPai) })
      ? (caminho || 'valor') : null;
  }
  if (typeof obj === 'number') {
    if (!CAMPOS_PROVADOS.has(campoPai) && !campoNumericoProvado(campoPai)
      && /^\d{10,}$/.test(String(Math.trunc(Math.abs(obj))))) {
      return caminho || 'valor';
    }
    return null;
  }
  if (!obj || typeof obj !== 'object') return null;
  if (profundidade > 12) return caminho || '[profundidade]';
  if (vistos.has(obj)) return caminho || '[ciclo]';
  vistos.add(obj);
  try {
    if (Array.isArray(obj)) {
      for (let indice = 0; indice < obj.length; indice += 1) {
        const achado = contemSegredo(obj[indice], `${caminho || 'lista'}.${indice}`, profundidade + 1, vistos, campoPai, contextoEmailHerdado);
        if (achado) return achado;
      }
      return null;
    }
    const entradasEmail = Object.entries(obj).filter(([chave, valor]) => CHAVES_EMAIL_PROVADO.has(chaveCompacta(chave))
      && typeof valor === 'string' && emailLimpo(valor));
    // Email em campo provado, volta 5: so objeto so de contato
    // provado passa. Irmao, pai ou ancestral fora da allowlist de
    // contato transforma o email em chave plausivel e bloqueia.
    const contextoEmailLocal = contextoEmailHerdado
      || !paiContatoProvado(campoPai)
      || Object.entries(obj).some(([chave, valor]) => !entradaContatoProvada(chave, valor, 0));
    if (entradasEmail.length && contextoEmailLocal) {
      return caminho ? `${caminho}.${entradasEmail[0][0]}` : entradasEmail[0][0];
    }
    // Estrutura aninhada valor e papel, volta 24: banana com
    // cotista numerico, cotista com banana numerico, antes e
    // depois com cotista numerico e cotista com antes e depois
    // numericos bloqueiam pela posicao na estrutura. Metrica
    // antes e depois, valor, gasto e ocorrencias, continua
    // contagem do dominio sem papel na estrutura.
    const entradas24 = Object.entries(obj);
    const numerico24 = (valor) => (typeof valor === 'number' && Number.isFinite(valor))
      || (typeof valor === 'string' && /^-?\d+(?:[.,]\d+)?$/.test(valor.trim()));
    const posicao24 = ['antes', 'depois', 'anterior', 'posterior', 'before', 'after', 'previous', 'next'];
    const paiPartes24 = partesChave(campoPai || '');
    const paiPapel24 = paiPartes24.length === 1 && cabecaIdentificador23(paiPartes24[0])
      && !['numeroantes', 'numerodepois', 'numeroanterior', 'numeroposterior'].includes(paiPartes24[0]);
    const paiPosicao24 = paiPartes24.length === 1 && posicao24.includes(paiPartes24[0]);
    const paiValorDesconhecido24 = paiPartes24.length === 1
      && !['detalhe', 'detalhes', 'dados', 'valor', 'valores', 'gasto', 'receita', 'ocorrencias', 'ocorrencia', 'numero', 'numeros', 'total', 'contagem', 'quantidade', 'cliques', 'impressoes', 'leads', 'vendas', 'conversoes', 'alcance', 'sessoes', 'usuarios', 'clientes', 'antes', 'depois', 'anterior', 'posterior', 'before', 'after'].includes(paiPartes24[0])
      && !['numeroantes', 'numerodepois', 'numeroanterior', 'numeroposterior'].includes(paiPartes24[0])
      && !objetoCategoria24(paiPartes24[0]) && !QUALIFICADOR_COMUM23.has(paiPartes24[0]);
    const temPapelNumerico24 = entradas24.some(([chave, valor]) => {
      const partes = partesChave(chave);
      return partes.length === 1 && cabecaIdentificador23(partes[0]) && numerico24(valor)
        && !campoMetricaContagem23(chave, valor);
    });
    const temIrmaoValor24 = entradas24.some(([chave, valor]) => {
      const partes = partesChave(chave);
      return numerico24(valor) && partes.length === 1
        && (posicao24.includes(partes[0])
          || (!cabecaIdentificador23(partes[0])
            && !['valor', 'valores', 'gasto', 'receita', 'ocorrencias', 'ocorrencia', 'numero', 'numeros', 'total', 'contagem', 'quantidade', 'cliques', 'impressoes', 'leads', 'vendas', 'conversoes', 'alcance', 'sessoes', 'usuarios', 'clientes', 'centavos', 'percentual', 'taxa', 'rate', 'ctr', 'cpc', 'cpm', 'cpl', 'cpa', 'roas', 'frequencia', 'ticket', 'margem', 'duracao', 'tempo'].includes(partes[0])
            && !objetoCategoria24(partes[0]) && !QUALIFICADOR_COMUM23.has(partes[0])));
    });
    if (temPapelNumerico24 && (temIrmaoValor24 || paiPosicao24 || paiValorDesconhecido24)) {
      return caminho || 'valor';
    }
    if (paiPapel24 && entradas24.some(([chave, valor]) => numerico24(valor)
      && partesChave(chave).length === 1
      && !['valor', 'valores', 'gasto', 'receita', 'ocorrencias', 'total', 'contagem', 'quantidade', 'cliques', 'impressoes', 'leads', 'vendas', 'conversoes', 'alcance', 'sessoes', 'usuarios', 'clientes'].includes(partesChave(chave)[0]))) {
      return caminho || 'valor';
    }
    for (const [chave, valor] of Object.entries(obj)) {
      const chaveComSegredo = textoContemSegredo(chave);
      const segmento = chaveComSegredo ? '[chave redigida]' : chave;
      const atual = caminho ? `${caminho}.${segmento}` : segmento;
      // Campo por estrutura, volta 23: identificador de pessoa,
      // papel ou documento desconhecido e estrutura numerica
      // antes e depois bloqueiam texto e numerico em qualquer
      // aninhamento, estado puro passa. Objeto comum provado e
      // metrica de contagem ou dinheiro com numero passam pelo
      // nome do campo, valor secreto dentro continua bloqueando
      // pelo texto abaixo.
      const estadoWake25 = ['impressoes_vistas', 'ids_vistos'].includes(chave)
        && Array.isArray(valor)
        && valor.every((item) => typeof item === 'string'
          && (/^[a-z0-9_-]{1,80}\|[a-f0-9]{16}$/i.test(item) || /^[a-z0-9_-]{1,80}$/i.test(item)));
      const comum23 = estadoWake25 || campoComum23(chave)
        || (objetoCategoria24(campoPai)
          && partesChave(chave).length === 1
          && ['numero', 'numeros', 'number', 'numbers', 'id', 'ids', 'codigo', 'codigos', 'code', 'codes', 'registro'].includes(partesChave(chave)[0]));
      const metrica23 = campoMetricaContagem23(chave, valor);
      const dinheiro26 = campoDinheiroPlausivel26(chave, valor);
      const temValor23 = valor !== undefined && valor !== null && valor !== '' && valor !== false;
      const numeroAntesDepoisMetrica23 = ['numero_antes', 'numero_depois'].includes(chave)
        && valor && typeof valor === 'object' && !Array.isArray(valor)
        && Object.entries(valor).every(([chaveNumero, valorNumero]) => /^[a-z0-9_]+$/i.test(chaveNumero)
          && (valorNumero === null || (typeof valorNumero === 'number' && Number.isFinite(valorNumero))));
      if (!comum23 && !metrica23 && !dinheiro26 && campoValorIdentificador26(chave, valor)) return atual;
      if (!dinheiro26 && (campoIdentificador23(chave, valor, campoPai)
        || campoValorAntesPapel24(chave, valor)
        || campoPapelDocumento24(chave, valor)) && temValor23 && !metrica23 && !estadoWake25
        && !(typeof valor === 'string' && urlLimpaProvada(valor)
          && partesChave(chave).some((parte) => ['link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'address', 'acesso', 'acessos', 'access'].includes(parte)))
        && !numeroAntesDepoisMetrica23
        && !estadoInstrumentoProvado(valor)
        && !(valor && typeof valor === 'object' && Object.keys(valor).length === 0)) return atual;
      const excecaoChaveLinkLimpo = typeof valor === 'string'
        && partesChave(chave).some((parte) => ['link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'address', 'acesso', 'acessos', 'access'].includes(parte))
        && urlLimpaProvada(valor);
      const excecaoChaveObjetoLink = valor && typeof valor === 'object'
        && partesChave(chave).some((parte) => ['link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'address', 'acesso', 'acessos', 'access'].includes(parte))
        && !partesChave(chave).some((parte) => ['temporario', 'temporaria', 'privado', 'privada', 'secreto', 'secreta', 'recuperacao', 'redefinicao', 'convite', 'ativacao', 'magico', 'magica', 'descartavel'].includes(parte));
      if (chaveComSegredo && !comum23 && !metrica23 && !dinheiro26 && !excecaoChaveLinkLimpo && !excecaoChaveObjetoLink
        && !campoMetricaNumerica(chave, valor)
        && !(campoIdentificadorVolta20(chave) && estadoInstrumentoProvado(valor))
        && !(chaveSemValor22(chave) && estadoInstrumentoProvado(valor))
        && !(campoIdentificador23(chave, valor, campoPai) && estadoInstrumentoProvado(valor))
        && !((campoValorAntesPapel24(chave, valor) || campoPapelDocumento24(chave, valor)) && estadoInstrumentoProvado(valor))
        && !(partesChave(chave).some((parte) => ['status', 'estado', 'situacao'].includes(parte)) && estadoInstrumentoProvado(valor))
        && !(typeof valor === 'string' && valorCampoFormaProvada(chaveCompacta(chave), valor) === true)
        && !(['codigoproduto', 'produtocodigo', 'productcode', 'sku', 'codigopeca', 'pecacodigo', 'codigoitem', 'itemcodigo', 'codigomodelo', 'modelocodigo', 'codigocategoria', 'categoriacodigo', 'pontoentregacodigo', 'codigopontoentrega', 'deliverypointcode', 'codigoponto', 'pontocodigo'].includes(chaveCompacta(chave)) && (typeof valor === 'number' || (typeof valor === 'string' && /^[a-z0-9][a-z0-9_-]{0,30}$/i.test(valor.trim()))))
        && !(chaveEstruturalSemValor(chave) && estadoCodigoProvado(valor))) return atual;
      if (!comum23 && !metrica23 && !dinheiro26 && !numeroAntesDepoisMetrica23 && campoInstrumentoForte(chave) && valor !== undefined && valor !== null && valor !== ''
        && !estadoInstrumentoProvado(valor)) return atual;
      // Campo identificador por conceito e forma, volta 20: texto
      // e numerico bloqueiam, estado expirado e vencido sem valor
      // passa em cabeca e campo novos.
      if (!comum23 && !metrica23 && !dinheiro26 && !numeroAntesDepoisMetrica23 && campoIdentificadorVolta20(chave) && valor !== undefined && valor !== null && valor !== ''
        && !estadoInstrumentoProvado(valor)
        && !(typeof valor === 'string' && urlLimpaProvada(valor) && partesChave(chave).some((parte) => ['link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'address', 'acesso', 'acessos', 'access'].includes(parte)))
        && !campoMetricaNumerica(chave, valor)) return atual;
      const temValor = valor !== undefined && valor !== null && valor !== '' && valor !== false;
      const compacta = chaveCompacta(chave);
      const forma = typeof valor === 'string' && temValor ? valorCampoFormaProvada(compacta, valor) : null;
      if (forma === false && !comum23 && !metrica23 && !dinheiro26) return atual;
      const campoComumCodigo22 = ['codigoproduto', 'produtocodigo', 'productcode', 'sku', 'codigopeca', 'pecacodigo', 'codigoitem', 'itemcodigo', 'codigomodelo', 'modelocodigo', 'codigocategoria', 'categoriacodigo', 'pontoentregacodigo', 'codigopontoentrega', 'deliverypointcode', 'codigoponto', 'pontocodigo'].includes(compacta)
        && (typeof valor === 'number' || (typeof valor === 'string' && /^[a-z0-9][a-z0-9_-]{0,30}$/i.test(valor.trim())));
      if (forma !== true) {
        // Excecao publica estreita do campo composto, volta 14:
        // linkPublico, linkBreve e acessoSuporte com valor em URL
        // limpa provada passam. Valor banana ou abc123 no mesmo
        // campo bloqueia pela regra do campo composto.
        const partesCampo = partesChave(chave);
        const excecaoLinkLimpo = typeof valor === 'string'
          && partesCampo.some((parte) => ['link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'address', 'acesso', 'acessos', 'access'].includes(parte))
          && urlLimpaProvada(valor);
        const excecaoObjetoLink = valor && typeof valor === 'object'
          && partesCampo.some((parte) => ['link', 'links', 'url', 'urls', 'endereco', 'enderecos', 'address', 'acesso', 'acessos', 'access'].includes(parte))
          && !partesCampo.some((parte) => ['temporario', 'temporaria', 'privado', 'privada', 'secreto', 'secreta', 'recuperacao', 'redefinicao', 'convite', 'ativacao', 'magico', 'magica', 'descartavel'].includes(parte));
        if (!comum23 && !metrica23 && !dinheiro26 && !numeroAntesDepoisMetrica23 && chaveTaxonomiaSensivel(chave) && typeof valor === 'string' && temValor
          && !estadoCodigoProvado(valor)
          && !/^-?\d+(?:[.,]\d+)?$/.test(valor.trim())
          && !urlLimpaProvada(valor)) return atual;
        if (!comum23 && !metrica23 && !dinheiro26 && !numeroAntesDepoisMetrica23 && !excecaoLinkLimpo && !excecaoObjetoLink && chaveCodigoSensivel(chave) && temValor && !estadoCodigoProvado(valor) && !campoMetricaNumerica(chave, valor) && !campoComumCodigo22) return atual;
        // Estado sem valor depois de cabeca forte, volta 17:
        // campo chave_ssh, assinatura_digital e qualquer campo
        // sensivel com expirado passa, com banana bloqueia.
        if (!comum23 && !metrica23 && !dinheiro26 && !numeroAntesDepoisMetrica23 && !excecaoLinkLimpo && !excecaoObjetoLink && chaveSensivel(chave) && temValor
          && !campoComumCodigo22
          && !(estadoCodigoProvado(valor)
            && !['ok', 'sim', 'nao', 'nenhum', 'nenhuma'].includes(normalizarTexto(String(valor)).trim()))
          && !campoMetricaNumerica(chave, valor)) return atual;
      }
      if (typeof valor === 'string' && temValor && forma === null) {
        if (!comum23 && !metrica23 && !CAMPOS_PROVADOS.has(compacta) && !campoNumericoProvado(compacta) && valorFormaToken(valor)) return atual;
        if (textoContemSegredo(valor, { campoNumericoProvado: campoNumericoProvado(compacta) })) return atual;
      }
      if (typeof valor === 'number' && !CAMPOS_PROVADOS.has(compacta) && !campoNumericoProvado(compacta)
        && /^\d{10,}$/.test(String(Math.trunc(Math.abs(valor))))) return atual;
      if (valor && typeof valor === 'object' && !estadoWake25) {
        const achado = contemSegredo(valor, atual, profundidade + 1, vistos, compacta, contextoEmailLocal);
        if (achado) return achado;
      }
    }
    return null;
  } finally {
    vistos.delete(obj);
  }
}

// Erro de cliente, arquivo ou modulo nunca sai com segredo dentro.
// Se depois de redigir ainda sobrar formato de segredo, sai so o generico.
function redigirSegredos(valor) {
  let texto = String(valor ?? '');
  const tinhaSegredo = textoContemSegredo(texto);
  if (tinhaSegredo) {
    // Fragmento de credencial pode ter forma de email depois da quebra
    // da URL. Com segredo no texto original, email sai mascarado.
    texto = texto.replace(/[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}/gi, '[email redigido]');
  }
  // URL fora da forma provada sai inteira, nao so o trecho do segredo.
  texto = texto.split(/(\s+)/).map((parte) => {
    const limpo = parte.replace(/^[([{<"']+|[)\]}>"',;:!?]+$/g, '');
    const normalizado = normalizarParaDeteccao(limpo);
    return tokenPareceUrl(normalizado) && !urlLimpaProvada(normalizado) ? '[url redigida]' : parte;
  }).join('');
  if (contemEmailComContextoPagamento(normalizarParaDeteccao(texto).toLowerCase())) {
    texto = texto.replace(/[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}/gi, '[email redigido]');
  }
  texto = texto
    .replace(/\b(?:otp|pin|2fa|mfa|totp|passcode|code|codigo|token|senha|password|autenticador|fator|verificacao|confirmacao|acesso\s+temporario)\b[^\n]{0,40}/gi, (trecho) => (contemCodigoSensivel(normalizarParaDeteccao(trecho)) ? '[codigo redigido]' : trecho))
    .replace(/(?:\b[a-z0-9]{1,2}\b[\s._/,:;|\u00b7\u2022-]+){3,}\b[a-z0-9]{1,2}\b/gi, (trecho) => (contemSequenciaEspacadaCodigo(trecho.toLowerCase(), 6) ? '[codigo redigido]' : trecho))
    .replace(/\d+(?:[^\p{L}\p{N}]+?\d+)+/gu, (trecho) => (contemDocumentoOuTelefone(trecho) ? '[documento redigido]' : trecho))
    .replace(/\b\d{11}\b|\b\d{14}\b|\b9\d{8}\b/g, '[documento redigido]')
    .replace(/\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b/gi, '[redigido]')
    .replace(/\b000201[0-9a-z]{20,}\b/gi, '[pix redigido]');
  texto = texto
    .replace(/https?:\/\/[^\s]+\/webhooks?\/[^\s]+/gi, '[webhook redigido]')
    .replace(/https?:\/\/hooks\.slack\.com\/\S+/gi, '[webhook redigido]')
    .replace(/\bpix["']?\s*[:=]\s*\S+/gi, '[pix redigido]')
    .replace(/\bpix["']?\s*[:=]/gi, '[pix redigido]')
    // Usuario pode ser vazio e a senha pode ter arroba literal ou codificada.
    // A troca vai ate o ultimo arroba do mesmo trecho sem espaco, para nao
    // sobrar fragmento da senha depois do primeiro arroba.
    .replace(/\b[a-z][a-z0-9+._-]*:\/\/[^\s/:@]*:[^\s]*@/gi, '[url com credencial redigida]')
    .replace(/\/\/[^\s/:@]*:[^\s]*@/g, '[url com credencial redigida]')
    // Usuario vazio em qualquer esquema, com ou sem arroba, barra invertida
    // e codificacao percentual. O que sobrar cai no generico logo abaixo.
    .replace(/\b[a-z][a-z0-9+._-]*(?::|%3a)(?:\/|\\|%2f){1,}(?::|%3a)[^\s]+/gi, '[url com credencial redigida]')
    .replace(/\b(pwd|password|passwd|passphrase|senha|pass)(\s*=\s*)(?:"[^"]*"|'[^']*'|[^\s;,]+)/gi, '$1$2[redigido]')
    .replace(/([?&;](?:key|api[-_]?key|apikey|access[-_]?token|token|auth|sig|signature|secret|password|passwd|sas|subscription[-_]?key|code)=)[^\s&;]+/gi, '$1[redigido]')
    .replace(/\b(bearer|basic)[:\s]+[a-z0-9+/=._-]+/gi, '$1 [redigido]')
    .replace(/\b([a-z0-9_-]*(?:secret|token|password|passwd|senha|segredo|api[-_]?key|access[-_]?key|private[-_]?key|signature|sharedaccess\w*|subscription[-_]?key|connection[-_]?string|session[-_]?id|csrf|mfa|totp|otp|pin|credential|credencial|authorization|cookie|webhook)[a-z0-9_-]*\s*[:=]\s*)\S+/gi, '$1[redigido]')
    .replace(/\b(?:sk-(?:ant-|proj-)?|sk_(?:live|test)_|rk_(?:live|test)_|whsec_|gh[pousr]_|github_pat_|glpat-|xox[baprs]-|AIza|GOCSPX-|ya29\.|hf_|npm_|pypi-|sbp_|mfa\.)[a-zA-Z0-9._-]+/gi, '[redigido]')
    .replace(/\beyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+/g, '[redigido]')
    .replace(/\b\d{8,}:[A-Za-z0-9_-]{20,}\b/g, '[redigido]')
    .replace(/\b[a-f0-9]{32,}\b/gi, '[redigido]')
    // Falha fechada na mascara: contexto de credencial com qualquer
    // separador, esquema sem barras, fragmento e query desconhecidos,
    // pix com valor na janela e token solto suspeito saem mascarados.
    // O que sobrar em forma de segredo cai no generico logo abaixo.
    .replace(/\b(bearer|basic|x[\s._-]*api[\s._-]*key|api[\s._-]*key|auth[\s._-]*header|authorization)[\s:_-]+\S+/gi, '$1 [redigido]')
    .replace(/\b[a-z][a-z0-9+.-]*:[^\s/:@]+:[^\s/@]+@?[^\s]*/gi, (trecho) => (textoContemSegredo(trecho) ? '[credencial redigida]' : trecho))
    .replace(/([?#][a-z0-9_-]+=)[^\s&;]+/gi, '$1[redigido]')
    .replace(/#[a-z0-9._~+/-]*\d[a-z0-9._~+/-]*/gi, '#[redigido]')
    .replace(/\bp[\s._/|-]*[i1!|][\s._/|-]*x+\b[^\n]{0,60}/gi, (trecho) => (contemPixComValor(trecho.toLowerCase()) ? '[pix redigido]' : trecho))
    .replace(/\b(?:chave|pagar|transferir|depositar|recebedor|favorecido|beneficiario|beneficiaria|credor|credora|reembolsar|quitar|ted)\b[^\n]{0,80}/gi, (trecho) => (contemPixComValor(normalizarParaDeteccao(trecho).toLowerCase())
      || contemEmailComContextoPagamento(normalizarParaDeteccao(trecho).toLowerCase()) ? '[pix redigido]' : trecho))
    .replace(/\b(?:manda|mandar|envia|enviar)\s+(?:pra|para)\b[^\n]{0,80}/gi, (trecho) => (contemPixComValor(normalizarParaDeteccao(trecho).toLowerCase())
      || contemEmailComContextoPagamento(normalizarParaDeteccao(trecho).toLowerCase()) ? '[pix redigido]' : trecho));
  texto = texto.split(/(\s+)/).map((parte) => (tokenSoltoSuspeito(parte) ? '[redigido]' : parte)).join('');
  if (textoContemSegredo(texto)) return 'detalhe sensivel redigido';
  return texto;
}

function escaparCsv(valor) {
  const texto = String(valor ?? '');
  return /[;"\n]/.test(texto) ? `"${texto.replace(/"/g, '""')}"` : texto;
}

function parseCsv(texto) {
  const linhas = String(texto || '').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n').replace(/\r/g, '\n').split('\n').filter((l) => l.trim());
  if (!linhas.length) return [];
  // Separador dois pontos aceito pela allowlist, volta 5, junto de
  // tab, ponto e virgula, pipe e virgula. Cabecalho provado decide.
  const candidatos = ['\t', ';', '|', ',', ':'];
  const separador = candidatos
    .map((candidato) => ({ candidato, total: linhas[0].split(candidato).length - 1 }))
    .sort((a, b) => b.total - a.total)[0].candidato;
  const lerLinha = (linha) => {
    const campos = [];
    let atual = '';
    let aspas = false;
    for (let i = 0; i < linha.length; i += 1) {
      const c = linha[i];
      if (c === '"') {
        if (aspas && linha[i + 1] === '"') { atual += '"'; i += 1; }
        else aspas = !aspas;
      } else if (c === separador && !aspas) {
        campos.push(atual.trim());
        atual = '';
      } else atual += c;
    }
    campos.push(atual.trim());
    return campos;
  };
  const cabecalhoBruto = lerLinha(linhas[0]).map((h) => h.trim().toLowerCase());
  // Cabecalho duplicado nao some, volta 11: segunda coluna Gasto
  // vira gasto__2 para o coletor julgar duplicado igual ou
  // divergente, em vez de sobrescrever em silencio.
  const contagem = {};
  const cabecalho = cabecalhoBruto.map((h) => {
    contagem[h] = (contagem[h] || 0) + 1;
    return contagem[h] > 1 ? `${h}__${contagem[h]}` : h;
  });
  return linhas.slice(1).map((linha) => {
    const valores = lerLinha(linha);
    const obj = {};
    cabecalho.forEach((h, i) => { obj[h] = valores[i] ?? ''; });
    return obj;
  });
}

function paraCsv(linhas, colunas) {
  const cabecalho = colunas.join(';');
  const corpo = linhas.map((linha) => colunas.map((c) => escaparCsv(linha[c])).join(';'));
  return [cabecalho, ...corpo].join('\n') + '\n';
}

function reais(centavosValor) {
  if (centavosValor === null || centavosValor === undefined) return 'sem dado';
  return `R$ ${(centavosValor / 100).toFixed(2).replace('.', ',')}`;
}

module.exports = {
  agoraIso, numero, inteiro, centavos, divisaoSegura, arredondar,
  idEstavel, contemSegredo, textoContemSegredo, redigirSegredos, normalizarTexto, normalizarConfundiveis, slugProvado, nomeProvado, idProvado, dataProvada, urlLimpaProvada, segmentoUrlProvado, emailLimpo, objetoComum25, parseCsv, paraCsv, reais,
  EXCECOES_PROVADAS, CONSTANTES_LIBERADORAS_REGISTRADAS,
};
