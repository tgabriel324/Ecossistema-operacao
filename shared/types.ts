export type NicheId = "pelicula" | "refrigeracao" | "beleza";
export type DataOrigin = "EXEMPLO" | "REAL";

export type RoleId =
  | "thomas"
  | "kael"
  | "raphael"
  | "luiz"
  | "vitor"
  | "cliente_dono"
  | "cliente_equipe"
  | "auditor"
  | "sistema";

export type PermissionKey =
  | "cockpit:read"
  | "owner:read"
  | "client_portal:read"
  | "approvals:decide_client"
  | "approvals:decide_internal"
  | "leads:read"
  | "leads:write"
  | "leads:assume"
  | "brain:read"
  | "brain:write"
  | "finance:read"
  | "finance:write"
  | "queue:read"
  | "queue:write"
  | "scripts:read"
  | "scripts:run"
  | "scripts:promote"
  | "scripts:audit_approve"
  | "agents:read"
  | "agents:run"
  | "content:read"
  | "content:write"
  | "content:approve"
  | "campaigns:read"
  | "campaigns:write"
  | "integrations:read"
  | "integrations:write"
  | "support:read"
  | "support:write"
  | "audit:read"
  | "quality:read"
  | "quality:write"
  | "ai:execute"
  | "backup:manage"
  | "lgpd:export"
  | "lgpd:delete_request"
  | "acquisition:read";

export interface Organization {
  id: string;
  nome: string;
  modo: "demo" | "production";
  planoEntradaBrl: number;
  downsellBrl: number;
  criadoEm: string;
}

export interface UserAccount {
  id: string;
  email: string;
  nome: string;
  role: RoleId;
  tenantId: string | null;
  ativo: boolean;
  criadoEm: string;
  ultimoLoginEm: string | null;
}

export interface AuthSession {
  authenticated: boolean;
  /** Senha certa, mas falta cadastrar a segunda etapa. */
  mfaPendente?: boolean;
  mfaAtivo?: boolean;
  needsSetup: boolean;
  envMode: "demo" | "production";
  envPasscodeActive: boolean;
  user: UserAccount | null;
  permissions: PermissionKey[];
  demoQuickAccounts?: Array<{ email: string; nome: string; role: RoleId; tenantId: string | null; label: string }>;
}

export interface Tenant {
  id: string;
  organizationId: string;
  nome: string;
  marca: string;
  nicho: NicheId;
  cidade: string;
  status: "ativo" | "pausado" | "onboarding" | "risco";
  plano: "operacao_1000" | "downsell_380";
  mensalidadeBrl: number;
  verbaAnuncioBrl: number;
  infraBrl: number;
  horasHumanasMes: number;
  custoHoraHumanaBrl: number;
  saudeConta: "saudavel" | "atencao" | "critica";
  riscoCancelamento: boolean;
  motivoRisco: string | null;
  upgradePotencial: string | null;
  origem: DataOrigin;
  imagemSlot: "pelicula" | "refrigeracao" | "beleza";
  siteUrl: string;
  whatsappDisplay: string;
  etapaOnboarding: number;
  criadoEm: string;
}

/** O que o cliente recebe da própria empresa. Custo, hora e risco são internos da Nyroh. */
export type TenantCliente = Omit<
  Tenant,
  "infraBrl" | "horasHumanasMes" | "custoHoraHumanaBrl" | "riscoCancelamento" | "motivoRisco" | "upgradePotencial" | "saudeConta" | "organizationId"
>;

export interface Contract {
  id: string;
  tenantId: string;
  plano: "operacao_1000" | "downsell_380";
  cobranca: "mensal" | "unico";
  valorUnicoBrl: number;
  valorMensalBrl: number;
  fidelidade: boolean;
  verbaSeparada: boolean;
  status: "ativo" | "pendente" | "pausado" | "encerrado";
  inicioEm: string;
  proximoVencimentoEm: string;
  observacoes: string;
  origem: DataOrigin;
}

export interface PaymentRecord {
  id: string;
  tenantId: string;
  contractId: string;
  competencia: string;
  valorBrl: number;
  metodo: "pix" | "cartao" | "boleto";
  status: "pago" | "pendente" | "atrasado" | "cancelado";
  vencimentoEm: string;
  pagoEm: string | null;
  referenciaExterna: string | null;
  origem: DataOrigin;
}

export interface ClientBrain {
  tenantId: string;
  versao: number;
  atualizadoEm: string;
  servicos: string[];
  faixaPreco: string;
  cidadesBairros: string[];
  capacidadeDiaria: string;
  horarios: string;
  garantia: string;
  formaPagamento: string;
  tomDeVoz: string;
  diferenciais: string[];
  provasAvaliacoes: string[];
  objecoesRespostas: Array<{ objecao: string; resposta: string }>;
  faqs: Array<{ pergunta: string; resposta: string }>;
  podeResponderSozinho: string[];
  exigeAprovacao: string[];
  nuncaPrometer: string[];
  responsavelLeadQuente: string;
  regrasComerciais: string;
  logoStatus: string;
  fotosReaisStatus: string;
  acessosOficiais: Array<{
    canal:
      | "Google Meu Negócio"
      | "Google Ads"
      | "Meta BM & Pixel"
      | "WhatsApp Cloud"
      | "Domínio & DNS"
      | "Instagram";
    status: "conectado" | "pendente" | "sem_acesso";
    nota: string;
  }>;
}

export interface NicheBrain {
  nicho: NicheId;
  titulo: string;
  clientesAmostra: number;
  cplQualificadoMedioBrl: number;
  taxaRespostaIdealMin: number;
  sazonalidade: string;
  melhoresHorarios: string[];
  criativosVencedores: string[];
  objecoesRecorrentes: string[];
  aprendizados: Array<{ id: string; texto: string; prova: string; criadoEm: string }>;
}

export interface IntegrationAdapter {
  id: string;
  tenantId: string | null;
  escopo: "cliente" | "interno_nyroh";
  provider: string;
  nome: string;
  status: "conectado" | "configurado_aguardando_sync" | "pendente_externa" | "erro";
  contaConectada: string | null;
  permissao: string;
  envNecessarias: string[];
  envPresentes: string[];
  ultimaSyncEm: string | null;
  ultimoErro: string | null;
  proximoPasso: string;
  donoBloqueio: string;
}

export interface LeadItem {
  id: string;
  tenantId: string;
  nome: string;
  origem: string;
  bairro: string;
  servicoInteresse: string;
  status: "novo" | "qualificando" | "quente" | "proposta" | "fechado" | "perdido" | "risco";
  qualificado: boolean;
  primeiraRespostaMin: number;
  ultimaMsgClienteEm: string;
  resumo: string;
  proximoPasso: string;
  responsavel: string;
  valorEstimadoBrl: number;
  assumidoPorHumano: boolean;
  telefone?: string | null;
  optOut?: boolean;
  /** A última proposta da IA para esta conversa, se ainda vale. */
  sugestao?: SugestaoIa | null;
  origemDado: DataOrigin;
  mensagens: Array<{
    id: string;
    autor: "cliente" | "agente" | "humano";
    texto: string;
    hora: string;
    externalId?: string;
    envio?: "recebida" | "registrada" | "enviando" | "enviada" | "falhou";
  }>;
}

export interface QuoteItem {
  id: string;
  tenantId: string;
  leadId: string;
  valorBrl: number;
  descricao: string;
  status: "enviado" | "aprovado" | "recusado" | "expirado";
  criadoEm: string;
  origem: DataOrigin;
}

export interface SaleItem {
  id: string;
  tenantId: string;
  leadId: string;
  quoteId: string | null;
  valorFechadoBrl: number;
  origemAtribuida: string;
  fechadoEm: string;
  motivo?: string | null;
  origem: DataOrigin;
}

export interface LossItem {
  id: string;
  tenantId: string;
  leadId: string;
  motivo: string;
  detalhe: string;
  valorPerdidoBrl: number;
  criadoEm: string;
  origem: DataOrigin;
}

export interface WorkOrderItem {
  id: string;
  tenantId: string;
  leadId: string | null;
  titulo: string;
  status: "aberta" | "em_andamento" | "concluida" | "cancelada";
  responsavel: string;
  prazo: string;
  criadoEm: string;
}

export interface QueueJob {
  id: string;
  tenantId: string;
  dedupKey: string;
  tipo: string;
  frente: string;
  agenteId: string;
  titulo: string;
  dono: string;
  prazo: string;
  fogo: boolean;
  bloqueio: string | null;
  prova: string | null;
  proximoPasso: string;
  escalonamento: string;
  tentativas: number;
  maxTentativas: number;
  status: "pending" | "done" | "error" | "dead";
  criadoEm: string;
  atualizadoEm: string;
}

export interface AgentItem {
  id: string;
  nome: string;
  grupo: string;
  funcao: string;
  limite: string;
  scriptId: string | null;
  status: "ativo" | "standby" | "erro";
  ultimaExecucaoEm: string | null;
  ultimaProva: string | null;
  ultimoErro: string | null;
  custoAcumuladoBrl: number;
  execucoes: number;
}

export interface ScriptTestCase {
  nome: string;
  entrada: Record<string, unknown>;
  esperadoOk: boolean;
  esperadoCampo?: string;
  esperadoValor?: unknown;
}

export interface ScriptItem {
  id: string;
  nome: string;
  frente: string;
  descricao: string;
  versao: number;
  versoesAnteriores: Array<{ versao: number; codigo: string; promovidoEm: string; nota: string }>;
  codigo: string;
  execucoes: number;
  economiaPorExecucaoBrl: number;
  custoPorExecucaoBrl: number;
  origem: "nativo" | "autocriado";
  status: "promovido" | "candidato" | "reprovado";
  autorId: string;
  aprovadoPorId: string | null;
  ultimaExecucaoEm: string | null;
  ultimoResultado: string | null;
  testes: ScriptTestCase[];
}

export interface ContentAsset {
  id: string;
  tenantId: string;
  frente: "site_seo_geo" | "social" | "reputacao" | "reativacao";
  tipo: "landing" | "schema_jsonld" | "reels_roteiro" | "carrossel" | "post" | "pedido_avaliacao" | "reativacao_msg";
  titulo: string;
  resumo: string;
  conteudo: string;
  status: "rascunho" | "ajuste_pedido" | "aprovado" | "publicado";
  comentarioCliente: string | null;
  qaResultado: { aprovado: boolean; avisos: string[] } | null;
  criadoEm: string;
  origem: DataOrigin;
}

export interface CampaignItem {
  id: string;
  tenantId: string;
  canal: "Meta Ads" | "Google Search";
  nome: string;
  status: "ativa" | "pausada" | "rascunho_pausado";
  orcamentoDiarioBrl: number;
  gastoTotalBrl: number;
  receitaBrl: number;
  conversasQualificadas: number;
  vendas: number;
  cpcBrl: number;
  frequencia: number;
  pixelOk: boolean;
  criativoPrincipal: string;
  diagnostico: string;
  origem: DataOrigin;
}

export interface SitePageItem {
  id: string;
  tenantId: string;
  slug: string;
  titulo: string;
  url: string;
  sslOk: boolean;
  seoOk: boolean;
  geoSchemaOk: boolean;
  ultimaChecagemEm: string | null;
  status: "rascunho" | "pronta_publicar" | "no_ar";
  origem: DataOrigin;
}

export interface ReviewItem {
  id: string;
  tenantId: string;
  clienteNome: string;
  nota: number | null;
  comentario: string;
  status: "pedido_enviado" | "publicada" | "pendente";
  criadoEm: string;
  origem: DataOrigin;
}

export interface ApprovalItem {
  id: string;
  numero: number;
  tenantId: string;
  escopo: "cliente" | "interno";
  tipo: "gastar" | "publicar" | "apagar" | "fechar" | "mudar_preco" | "desconto" | "mensagem_sensivel";
  titulo: string;
  detalhe: string;
  previewExato: string;
  canal: string;
  valorBrl: number | null;
  recomendacao: string;
  status: "pendente" | "aprovado" | "ajuste_pedido" | "recusado";
  comentario: string | null;
  decididoPor: string | null;
  decididoEm: string | null;
  criadoEm: string;
  expiraEm?: string | null;
  consumidaEm?: string | null;
  origem: DataOrigin;
}

export interface FileItem {
  id: string;
  tenantId: string;
  categoria: "diagnostico" | "criativo" | "relatorio" | "contrato" | "comprovante" | "logo" | "foto_real";
  titulo: string;
  resumo: string;
  tamanhoLabel: string;
  criadoEm: string;
  origem: DataOrigin;
  hasBinary?: boolean;
  mimeType?: string | null;
  originalName?: string | null;
  uploadedBy?: string | null;
}

export interface WorkerRunSummary {
  ultimaExecucaoEm: string;
  motivo: string;
  pagamentosMarcadosAtrasados: number;
  alertasFilaCriados: number;
  webhooksReprocessados: number;
  notificacoesSlaCriadas: number;
  candidatosRetencaoLgpd: number;
}

export interface AuditLogItem {
  id: string;
  tenantId: string | null;
  autorId: string;
  autorNome: string;
  autorRole: RoleId;
  acao: string;
  entidade: string;
  entidadeId: string;
  antesJson: string | null;
  depoisJson: string | null;
  motivo: string;
  origem: string;
  criadoEm: string;
}

export interface CostLedgerEntry {
  id: string;
  tenantId: string;
  tipo: "script" | "llm" | "humano" | "infra";
  acao: string;
  custoBrl: number;
  tokens: number;
  horas: number;
  criadoEm: string;
}

export interface SupportTicket {
  id: string;
  tenantId: string;
  titulo: string;
  descricao: string;
  prioridade: "normal" | "alta" | "crise";
  status: "aberto" | "em_atendimento" | "escalado_thomas" | "resolvido";
  responsavelAtual: string;
  abertoPor: string;
  criadoEm: string;
  atualizadoEm: string;
  mensagens: Array<{ id: string; autor: string; papel: string; texto: string; criadoEm: string }>;
}

export interface NotificationItem {
  id: string;
  tenantId: string | null;
  paraRole: string;
  titulo: string;
  texto: string;
  lida: boolean;
  criadoEm: string;
}

export interface VariableChange {
  id: string;
  tenantId: string;
  chave: string;
  camada: "mae" | "nicho" | "cliente" | "campanha";
  valorAnterior: string;
  valorNovo: string;
  versao: number;
  autor: string;
  motivo: string;
  criadoEm: string;
}

export interface DiagnosisRecord {
  id: string;
  tenantId: string;
  url: string;
  criadoEm: string;
  checks: Record<string, unknown>;
  analiseIa: string | null;
  roadmap: Array<{ prioridade: "alta" | "media" | "baixa"; acao: string; impacto: string; frente: string }>;
  origem: "REAL_HTTP" | "EXEMPLO";
}

export interface WebhookEvent {
  id: string;
  provider: string;
  externalEventId: string;
  tenantId: string | null;
  status: "recebido" | "processado" | "duplicado" | "erro" | "retry";
  tentativas: number;
  resumo: string;
  erro: string | null;
  recebidoEm: string;
}

export interface MasterChecklistItem {
  id: string;
  categoria: string;
  item: string;
  status: "sim" | "parcial" | "nao";
  evidencia: string;
  donoBloqueio: string | null;
  atualizadoEm: string;
}

export interface MarginReport {
  tenantId: string;
  nome: string;
  plano: "operacao_1000" | "downsell_380";
  mensalidadeBrl: number;
  custoLlmBrl: number;
  custoScriptBrl: number;
  infraBrl: number;
  horasHumanas: number;
  custoHumanoBrl: number;
  custoTotalBrl: number;
  margemBrl: number;
  margemPct: number;
  /** Mensal: o mês atual. Único: o pagamento contra tudo que já custou. */
  cobranca: "mensal" | "unico";
  receitaBrl: number;
  status: "saudavel" | "atencao" | "prejuizo";
}

/** Texto que a IA preparou. Só vira mensagem quando alguém usa, ou quando a autonomia foi ganha. */
export interface SugestaoIa {
  id: string;
  resposta: string;
  temperatura: "frio" | "morno" | "quente" | "risco";
  intencao: string;
  precisaHumano: boolean;
  motivo: string;
  avisos: string[];
  estado: "sugerida" | "usada" | "editada" | "descartada" | "vencida" | "falhou" | "enviada_sozinha";
  criadoEm: string;
}
/** Números de um mês, só com o que foi registrado. */
export interface RelatorioMensal {
  competencia: string;
  contatos: number;
  respostaMediaMin: number | null;
  orcamentos: number;
  valorOrcadoBrl: number;
  vendas: number;
  valorVendidoBrl: number;
  perdas: number;
  /** Nulo quando a conta de anúncio não está ligada. */
  gastoAnunciosBrl: number | null;
  origens: Array<{ origem: string; contatos: number; vendas: number; valorBrl: number; gastoBrl: number | null }>;
  motivosVenda: Array<{ motivo: string; vezes: number }>;
  motivosPerda: Array<{ motivo: string; vezes: number }>;
}
export interface RegraDeNicho {
  id: string;
  nicho: string;
  tipo: "venda" | "perda";
  motivo: string;
  prova: string;
  /** O que fazer, escrito pelo Thomas ao aprovar. */
  regra: string | null;
  estado: "pendente" | "aprovada" | "recusada";
}

export interface IaDoCliente {
  tenantId: string;
  gastoBrl: number;
  limiteBrl: number;
  autonomia: "sugerir" | "sozinha";
  usadas: number;
  editadas: number;
  descartadas: number;
  falhas: number;
  sozinhas: number;
  liberada: boolean;
  faltam: string[];
}

/** O que a tela interna mostra do núcleo e dos agentes. */
export interface EstadoNucleo {
  ligado: boolean;
  pendentes: number;
  parados: Array<{ id: string; tipo: string; tenantId: string | null; erro: string; criadoEm: string }>;
  decisoes: Array<{ agente: string; decisao: string; motivo: string; evento: string; tenantId: string | null; em: string }>;
}

export interface ClientPortalBootstrap {
  mode: "client";
  auth: AuthSession;
  tenant: TenantCliente;
  contract: Contract | null;
  payments: PaymentRecord[];
  brain: ClientBrain;
  approvals: ApprovalItem[];
  leads: LeadItem[];
  quotes: QuoteItem[];
  sales: SaleItem[];
  losses: LossItem[];
  workOrders: WorkOrderItem[];
  contentAssets: ContentAsset[];
  campaigns: CampaignItem[];
  sitePages: SitePageItem[];
  reviews: ReviewItem[];
  files: FileItem[];
  supportTickets: SupportTicket[];
  diagnoses: DiagnosisRecord[];
  integrations: IntegrationAdapter[];
  notifications: NotificationItem[];
  aiConfigured: boolean;
  /** Falso: a resposta fica guardada aqui e a pessoa manda pelo próprio WhatsApp. */
  whatsappLigado: boolean;
  mesAtual: RelatorioMensal;
  mesesFechados: RelatorioMensal[];
}

export interface InternalBootstrap {
  mode: "internal";
  auth: AuthSession;
  organization: Organization;
  tenants: Tenant[];
  users: UserAccount[];
  contracts: Contract[];
  payments: PaymentRecord[];
  clientBrains: ClientBrain[];
  nicheBrains: NicheBrain[];
  integrations: IntegrationAdapter[];
  leads: LeadItem[];
  quotes: QuoteItem[];
  sales: SaleItem[];
  losses: LossItem[];
  workOrders: WorkOrderItem[];
  queueJobs: QueueJob[];
  agents: AgentItem[];
  scriptsLibrary: ScriptItem[];
  contentAssets: ContentAsset[];
  campaigns: CampaignItem[];
  sitePages: SitePageItem[];
  reviews: ReviewItem[];
  approvals: ApprovalItem[];
  files: FileItem[];
  auditLogs: AuditLogItem[];
  costLedger: CostLedgerEntry[];
  supportTickets: SupportTicket[];
  notifications: NotificationItem[];
  variablesHistory: VariableChange[];
  diagnoses: DiagnosisRecord[];
  webhookEvents: WebhookEvent[];
  masterChecklist: MasterChecklistItem[];
  marginReports: MarginReport[];
  aiConfigured: boolean;
  activeModel: string;
  workerStatus: WorkerRunSummary | null;
  nucleo: EstadoNucleo;
  /** Por que a IA está desligada, ou nulo quando está ligada. */
  iaFalta: string | null;
  iaPorCliente: IaDoCliente[];
  regrasDeNicho: RegraDeNicho[];
  canais: Array<{ provider: string; contaExterna: string; tenantId: string }>;
}

export type BootstrapPayload = ClientPortalBootstrap | InternalBootstrap;
