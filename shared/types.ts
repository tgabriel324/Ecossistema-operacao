export type NicheId = "pelicula" | "refrigeracao" | "beleza";
export type DataOrigin = "EXEMPLO" | "REAL";

export interface Tenant {
  id: string;
  nome: string;
  marca: string;
  nicho: NicheId;
  cidade: string;
  status: "ativo" | "pausado" | "onboarding";
  mensalidadeBrl: number;
  verbaAnuncioBrl: number;
  infraBrl: number;
  horasHumanasMes: number;
  custoHoraHumanaBrl: number;
  origem: DataOrigin;
  imagemSlot: "pelicula" | "refrigeracao" | "beleza";
  siteUrl: string;
  whatsappDisplay: string;
  criadoEm: string;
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
  acessosOficiais: Array<{
    canal: "Google Meu Negócio" | "Google Ads" | "Meta BM & Pixel" | "WhatsApp Cloud" | "Domínio & DNS" | "Instagram";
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

export interface ApprovalItem {
  id: string;
  numero: number;
  tenantId: string;
  tipo: "gastar" | "publicar" | "apagar" | "fechar" | "mudar_preco";
  titulo: string;
  detalhe: string;
  canal: string;
  valorBrl: number | null;
  recomendacao: string;
  status: "pendente" | "aprovado" | "recusado";
  decididoPor: string | null;
  decididoEm: string | null;
  criadoEm: string;
  origem: DataOrigin;
}

export interface QueueJob {
  id: string;
  tenantId: string;
  dedupKey: string;
  tipo: string;
  titulo: string;
  dono: string;
  prazo: string;
  fogo: boolean;
  tentativas: number;
  maxTentativas: number;
  status: "pending" | "done" | "dead";
  criadoEm: string;
  atualizadoEm: string;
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
  ultimaExecucaoEm: string | null;
  ultimoResultado: string | null;
  testes: ScriptTestCase[];
}

export interface CostLedgerEntry {
  id: string;
  tenantId: string;
  tipo: "script" | "llm" | "humano";
  acao: string;
  custoBrl: number;
  tokens: number;
  horas: number;
  criadoEm: string;
}

export interface LeadItem {
  id: string;
  tenantId: string;
  nome: string;
  origem: string;
  bairro: string;
  servicoInteresse: string;
  status: "novo" | "qualificando" | "quente" | "proposta" | "fechado" | "perdido" | "risco";
  primeiraRespostaMin: number;
  ultimaMsgClienteEm: string;
  resumo: string;
  valorEstimadoBrl: number;
  assumidoPorHumano: boolean;
  mensagens: Array<{
    id: string;
    autor: "cliente" | "agente" | "humano";
    texto: string;
    hora: string;
  }>;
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

export interface ContentAsset {
  id: string;
  tenantId: string;
  frente: "site_seo_geo" | "social" | "reputacao";
  tipo: "landing" | "schema_jsonld" | "reels_roteiro" | "carrossel" | "post" | "pedido_avaliacao";
  titulo: string;
  resumo: string;
  conteudo: string;
  status: "rascunho" | "aprovado" | "publicado";
  qaResultado: { aprovado: boolean; avisos: string[] } | null;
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

export interface FunnelNode {
  id: string;
  tenantId: string;
  zona: "Descoberta" | "Interesse" | "Conversa" | "Fechamento" | "Entrega" | "Retencao";
  ordem: number;
  titulo: string;
  dono: string;
  custoBrl: number;
  receitaBrl: number;
  entrada: number;
  saida: number;
  proximoPasso: string;
  subfunil: Array<{ etapa: string; taxa: string; nota: string }>;
  pecas: string[];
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

export interface StoreState {
  versao: number;
  tenants: Tenant[];
  clientBrains: ClientBrain[];
  nicheBrains: NicheBrain[];
  approvals: ApprovalItem[];
  queueJobs: QueueJob[];
  scriptsLibrary: ScriptItem[];
  costLedger: CostLedgerEntry[];
  leads: LeadItem[];
  campaigns: CampaignItem[];
  contentAssets: ContentAsset[];
  variablesHistory: VariableChange[];
  funnelNodes: FunnelNode[];
  diagnoses: DiagnosisRecord[];
  authConfig: {
    adminPassHash: string | null;
    adminEmail: string;
  };
}

export interface MarginReport {
  tenantId: string;
  nome: string;
  mensalidadeBrl: number;
  custoLlmBrl: number;
  custoScriptBrl: number;
  infraBrl: number;
  horasHumanas: number;
  custoHumanoBrl: number;
  custoTotalBrl: number;
  margemBrl: number;
  margemPct: number;
  status: "saudavel" | "atencao" | "prejuizo";
}

export interface AuthSession {
  authenticated: boolean;
  needsSetup: boolean;
  envPasscodeActive: boolean;
  operatorEmail: string | null;
}

export interface BootstrapPayload {
  auth: AuthSession;
  store: Omit<StoreState, "authConfig">;
  marginReports: MarginReport[];
  aiConfigured: boolean;
  activeModel: string;
}
