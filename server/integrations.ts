import { ultimaLeitura } from "./canais/anuncios.ts";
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
    envNecessarias: ["WHATSAPP_ACCESS_TOKEN", "META_APP_SECRET", "WHATSAPP_VERIFY_TOKEN", "WHATSAPP_ENVIO"],
    proximoPasso: "Criar o app na Meta, pôr as chaves e ligar o número ao cliente aqui embaixo.",
    donoBloqueio: "Thomas / Cliente",
  },
  {
    id: "meta-ads-ig",
    escopo: "cliente",
    provider: "meta_ads",
    nome: "Meta Ads",
    permissao: "Só leitura do gasto por anúncio. O app não cria nem liga anúncio",
    envNecessarias: ["META_ACCESS_TOKEN", "ANUNCIOS_LEITURA"],
    proximoPasso: "Aceitar o convite no Business Manager e ligar a conta de anúncio ao cliente.",
    donoBloqueio: "Cliente / Raphael",
  },
  {
    id: "google-ads",
    escopo: "cliente",
    provider: "google_ads",
    nome: "Google Ads (MCC)",
    permissao: "Só leitura do gasto por campanha, por convite oficial",
    envNecessarias: ["GOOGLE_ADS_DEVELOPER_TOKEN", "GOOGLE_ADS_REFRESH_TOKEN", "GOOGLE_ADS_CLIENT_ID", "GOOGLE_ADS_CLIENT_SECRET", "GOOGLE_ADS_VERSAO", "ANUNCIOS_LEITURA"],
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
    envNecessarias: ["PAYMENT_WEBHOOK_SECRET"],
    proximoPasso: "No Asaas, criar a cobrança com a referência daqui e apontar o aviso para /api/webhooks/billing.",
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
    provider: "ia",
    nome: "IA (Claude, Gemini, Muse ou compatível)",
    permissao: "Prepara texto e análise, com custo registrado e limite por cliente",
    envNecessarias: [{ claude: "ANTHROPIC_API_KEY", gemini: "GEMINI_API_KEY", compativel: "IA_COMPATIVEL_CHAVE" }[estadoIa().provedor] ?? "IA_PROVEDOR"],
    proximoPasso: estadoIa().falta ?? `Ligada em ${estadoIa().modelo}.`,
    donoBloqueio: "Thomas",
  },
  {
    id: "datastorm-interno",
    escopo: "interno_nyroh",
    provider: "datastorm",
    nome: "DataStorm (Aquisição Interna Nyroh)",
    permissao: "Separado da operação dos clientes: só prospecção da Nyroh",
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
      ultimaSyncEm: ultimaLeitura(def.provider)?.em ?? null,
      ultimoErro: ultimaLeitura(def.provider)?.erro ?? null,
      proximoPasso: allPresent
        ? (ultimaLeitura(def.provider)?.erro ?? "As chaves estão no servidor. Falta conferir com um uso de verdade.")
        : `Faltam variáveis no servidor: ${def.envNecessarias.filter((e) => !present.includes(e)).join(", ")}. ${def.proximoPasso}`,
      donoBloqueio: def.donoBloqueio,
    };
  });
}
