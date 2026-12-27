import { estadoIa } from "./ia/provedores.ts";
import type { IntegrationAdapter } from "../shared/types.ts";

interface AdapterDef {
  id: string;
  escopo: "cliente" | "interno_nyroh";
  provider: string;
  nome: string;
  permissao: string;
  envNecessarias: string[];
  proximoPasso: string;
  donoBloqueio: string;
}

const ADAPTER_DEFS: AdapterDef[] = [
  {
    id: "whatsapp-cloud",
    escopo: "cliente",
    provider: "whatsapp",
    nome: "WhatsApp Cloud API Oficial",
    permissao: "Mensagens e webhooks oficiais (nunca automação pirata)",
    envNecessarias: ["WHATSAPP_ACCESS_TOKEN", "WHATSAPP_PHONE_NUMBER_ID", "WHATSAPP_VERIFY_TOKEN"],
    proximoPasso: "Criar app no Meta Developers e informar token permanente + número.",
    donoBloqueio: "Thomas / Cliente",
  },
  {
    id: "meta-ads-ig",
    escopo: "cliente",
    provider: "meta",
    nome: "Meta Ads & Instagram",
    permissao: "Convite de parceiro no BM (leitura + rascunhos pausados)",
    envNecessarias: ["META_APP_ID", "META_ACCESS_TOKEN"],
    proximoPasso: "Aceitar convite oficial no Business Manager e validar Pixel.",
    donoBloqueio: "Cliente / Raphael",
  },
  {
    id: "google-ads",
    escopo: "cliente",
    provider: "google_ads",
    nome: "Google Ads (MCC)",
    permissao: "Convite oficial MCC (nunca senha)",
    envNecessarias: ["GOOGLE_ADS_DEVELOPER_TOKEN", "GOOGLE_ADS_REFRESH_TOKEN"],
    proximoPasso: "Concluir verificação MCC e vincular conta do cliente.",
    donoBloqueio: "Thomas / Cliente",
  },
  {
    id: "google-business-profile",
    escopo: "cliente",
    provider: "gbp",
    nome: "Google Business Profile",
    permissao: "Convite gerente para avaliações e horários",
    envNecessarias: ["GOOGLE_OAUTH_CLIENT_ID", "GOOGLE_OAUTH_REFRESH_TOKEN"],
    proximoPasso: "Aceitar acesso gerente no Perfil da Empresa.",
    donoBloqueio: "Cliente",
  },
  {
    id: "site-dns-analytics",
    escopo: "cliente",
    provider: "dns",
    nome: "Site, Domínio, DNS & Analytics",
    permissao: "Apontamento CNAME + leitura GA4/GSC",
    envNecessarias: ["DEPLOY_PROVIDER_TOKEN", "GA4_PROPERTY_ID"],
    proximoPasso: "Configurar DNS da landing page e validar SSL/JSON-LD.",
    donoBloqueio: "Cliente / Engenharia",
  },
  {
    id: "email-transacional",
    escopo: "cliente",
    provider: "email",
    nome: "E-mail Transacional",
    permissao: "Envio de recuperação de acesso, contratos e relatórios",
    envNecessarias: ["SMTP_HOST", "SMTP_USER", "SMTP_PASS"],
    proximoPasso: "Definir provedor SMTP/Resend e verificar domínio remetente.",
    donoBloqueio: "Thomas",
  },
  {
    id: "gateway-pagamento",
    escopo: "cliente",
    provider: "billing",
    nome: "Gateway de Pagamento (Pix / Cartão / Boleto)",
    permissao: "Cobrança de R$ 1.000 por mês ou R$ 380 uma vez, com aviso de pagamento",
    envNecessarias: ["PAYMENT_API_KEY", "PAYMENT_WEBHOOK_SECRET"],
    proximoPasso: "Conectar Asaas ou Stripe e apontar webhook /api/webhooks/billing.",
    donoBloqueio: "Thomas",
  },
  {
    id: "armazenamento-arquivos",
    escopo: "cliente",
    provider: "storage",
    nome: "Armazenamento de Arquivos (Fotos & Contratos)",
    permissao: "Upload privado assinado por cliente",
    envNecessarias: ["STORAGE_BUCKET_URL", "STORAGE_ACCESS_KEY"],
    proximoPasso: "Configurar bucket privado (R2/S3/GCS) para fotos reais e contratos.",
    donoBloqueio: "Thomas",
  },
  {
    id: "gemini-server-side",
    escopo: "interno_nyroh",
    provider: "gemini",
    nome: "IA Server-Side (Gemini Interactions)",
    permissao: "Julgamento estruturado server-side com custo registrado",
    envNecessarias: [{ claude: "ANTHROPIC_API_KEY", gemini: "GEMINI_API_KEY", compativel: "IA_COMPATIVEL_CHAVE" }[estadoIa().provedor] ?? "IA_PROVEDOR"],
    proximoPasso: estadoIa().falta ?? `Ligada em ${estadoIa().modelo}.`,
    donoBloqueio: "Thomas",
  },
  {
    id: "datastorm-interno",
    escopo: "interno_nyroh",
    provider: "datastorm",
    nome: "DataStorm (Aquisição Interna Nyroh)",
    permissao: "Separado da operação dos clientes — apenas prospecção Nyroh",
    envNecessarias: ["DATASTORM_API_URL", "DATASTORM_TOKEN"],
    proximoPasso: "Operação interna opcional para Vitor quando autorizado.",
    donoBloqueio: "Vitor / Thomas",
  },
];

export function listIntegrationsStatus(tenantId?: string | null): IntegrationAdapter[] {
  return ADAPTER_DEFS.filter((def) => !tenantId || def.escopo === "cliente").map((def) => {
    const present = def.envNecessarias.filter((k) => Boolean(process.env[k]?.trim()));
    const allPresent = present.length === def.envNecessarias.length;
    return {
      id: def.id,
      tenantId: tenantId || null,
      escopo: def.escopo,
      provider: def.provider,
      nome: def.nome,
      status: allPresent ? "configurado_aguardando_sync" : "pendente_externa",
      contaConectada: allPresent ? `Credencial detectada (${present.join(", ")})` : null,
      permissao: def.permissao,
      envNecessarias: def.envNecessarias,
      envPresentes: present,
      ultimaSyncEm: null,
      ultimoErro: null,
      proximoPasso: allPresent
        ? "Credenciais presentes no servidor. Executar sincronização de teste."
        : `Faltam variáveis no servidor: ${def.envNecessarias.filter((e) => !present.includes(e)).join(", ")}. ${def.proximoPasso}`,
      donoBloqueio: def.donoBloqueio,
    };
  });
}
