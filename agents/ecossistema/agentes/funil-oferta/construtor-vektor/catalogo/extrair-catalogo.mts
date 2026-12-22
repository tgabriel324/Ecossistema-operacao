// Extrator bruto do catalogo de cards do Vektor final local.
// Uso, a partir da raiz do codigo fonte:
//   ./node_modules/.bin/tsx ~/workspace/nyroh-ecossistema-agentes/agentes/funil-oferta/construtor-vektor/catalogo/extrair-catalogo.mts
// Le somente arquivos locais. Nao gasta, nao envia, nao apaga, nao toca producao.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const SRC = '/home/hatch/workspace/vektor-deploy-2026-12-21/candidato-ditho-final';
const OUT = '/home/hatch/workspace/nyroh-ecossistema-agentes/agentes/funil-oferta/construtor-vektor/catalogo/catalogo-bruto.json';

// Importacao dinamica dos modulos reais, para usar os valores de runtime e nao copia manual.
const typesMod: any = await import(join(SRC, 'src/shared/types.ts'));
const extCatalogMod: any = await import(join(SRC, 'src/shared/extendedNodeCatalog.ts'));
const extSpecsMod: any = await import(join(SRC, 'src/shared/extendedNodeSpecs.ts'));
const templatesMod: any = await import(join(SRC, 'src/shared/templates.ts'));
const blocksMod: any = await import(join(SRC, 'src/shared/funnelBlocks.ts'));
const funnelMathMod: any = await import(join(SRC, 'src/shared/funnelMath.ts'));

const NODE_CATALOG: any[] = typesMod.NODE_CATALOG;
const PALETTE_SOURCE_GROUPS: any[] = typesMod.PALETTE_SOURCE_GROUPS;
const CATEGORY_LABELS: Record<string, string> = typesMod.CATEGORY_LABELS;
const EXTENDED_NODE_CATALOG: any[] = extCatalogMod.EXTENDED_NODE_CATALOG;
const EXTENDED_NODE_SPECS: Record<string, any> = extSpecsMod.EXTENDED_NODE_SPECS;
const FUNNEL_TEMPLATES: any[] = templatesMod.FUNNEL_TEMPLATES;
const FUNNEL_BLOCKS: any[] = blocksMod.FUNNEL_BLOCKS;
const NODE_FLOW_RECOMMENDATIONS: Record<string, string[]> = blocksMod.NODE_FLOW_RECOMMENDATIONS;

const FILES = {
  types: 'src/shared/types.ts',
  extendedNodeTypes: 'src/shared/extendedNodeTypes.ts',
  extendedNodeCatalog: 'src/shared/extendedNodeCatalog.ts',
  extendedNodeSpecs: 'src/shared/extendedNodeSpecs.ts',
  templates: 'src/shared/templates.ts',
  funnelBlocks: 'src/shared/funnelBlocks.ts',
  funnelMathDependencia: 'src/shared/funnelMath.ts',
  nodeCardBody: 'src/components/NodeCardBody.tsx',
  nodeIcon: 'src/components/NodeIcon.tsx',
  extendedNodeIcons: 'src/components/extendedNodeIcons.tsx',
  extendedNodeCardPreview: 'src/components/ExtendedNodeCardPreview.tsx',
  funnelCanvas: 'src/components/FunnelCanvas.tsx',
  funnelDashboard: 'src/components/FunnelDashboardView.tsx',
  nodeSpecInspector: 'src/components/NodeSpecInspectorSection.tsx',
  extendedCardsMetaSocial: 'src/components/extendedCards/metaAndSocialCards.tsx',
  extendedCardsMetaInfra: 'src/components/extendedCards/metaInfraCards.tsx',
  extendedCardsChannelsTracking: 'src/components/extendedCards/channelsAndTrackingCards.tsx',
  extendedCardsPagesEcomSaas: 'src/components/extendedCards/pagesEcomSaasCards.tsx',
  extendedCardsEmailSalesCsAiLaunch: 'src/components/extendedCards/emailSalesCsAiLaunchCards.tsx',
  extendedCardsShared: 'src/components/extendedCards/shared.ts',
} as const;

type FileKey = keyof typeof FILES;
const linesCache = new Map<FileKey, string[]>();
function lines(key: FileKey): string[] {
  if (!linesCache.has(key)) {
    linesCache.set(key, readFileSync(join(SRC, FILES[key]), 'utf8').split('\n'));
  }
  return linesCache.get(key)!;
}
function fonte(key: FileKey, linha: number | null) {
  return { arquivo: FILES[key], linha };
}
// Regra do Thomas: sem travessao gigante no texto entregue.
// Textos de instancia de template que trazem esse sinal no fonte sao normalizados aqui.
// Type, label e shortDesc do catalogo nao trazem esse sinal, conferido na reconciliacao.
function semTravessaoGigante(v: unknown): unknown {
  if (typeof v === 'string') return v.replaceAll(' — ', ', ').replaceAll('—', '-');
  if (Array.isArray(v)) return v.map(semTravessaoGigante);
  if (v && typeof v === 'object') {
    return Object.fromEntries(Object.entries(v as any).map(([k, val]) => [k, semTravessaoGigante(val)]));
  }
  return v;
}
function findLine(key: FileKey, re: RegExp, from = 0, to?: number): number | null {
  const ls = lines(key);
  const end = to ?? ls.length;
  for (let i = from; i < end; i++) if (re.test(ls[i])) return i + 1;
  return null;
}
function domainBefore(key: FileKey, line1: number): string | null {
  const ls = lines(key);
  for (let i = line1 - 2; i >= 0; i--) {
    const m = ls[i].match(/^\s*\/\/\s*(.+?)\s*$/);
    if (m && !m[1].startsWith('===')) return m[1];
    if (/export const|export type/.test(ls[i])) break;
  }
  return null;
}

// Unioes de tipos, parseadas do texto fonte.
function parseUnion(key: FileKey, startRe: RegExp, endMarker: string): { type: string; linha: number }[] {
  const ls = lines(key);
  const start = ls.findIndex((l) => startRe.test(l));
  const out: { type: string; linha: number }[] = [];
  for (let i = start + 1; i < ls.length; i++) {
    if (ls[i].includes(endMarker)) break;
    const m = ls[i].match(/^\s*\|\s*'([a-z0-9_]+)'/);
    if (m) out.push({ type: m[1], linha: i + 1 });
  }
  return out;
}
const coreUnion = parseUnion('types', /export type NodeTypeId =/, 'ExtendedNodeTypeId');
const extUnion = parseUnion('extendedNodeTypes', /export type ExtendedNodeTypeId =/, 'meta_quarantine_appeal');
const extUnionAll = [...extUnion, { type: 'meta_quarantine_appeal', linha: findLine('extendedNodeTypes', /meta_quarantine_appeal/)! }];
const coreSet = new Set(coreUnion.map((x) => x.type));
const extSet = new Set(extUnionAll.map((x) => x.type));

// Icones do nucleo, parse do switch em NodeIcon.tsx.
const coreIcons = new Map<string, any>();
{
  const ls = lines('nodeIcon');
  let pending: { type: string; linha: number }[] = [];
  for (let i = 0; i < ls.length; i++) {
    const caseM = ls[i].match(/^\s*case '([a-z0-9_]+)':/);
    if (caseM) { pending.push({ type: caseM[1], linha: i + 1 }); continue; }
    if (pending.length && /icon = </.test(ls[i])) {
      const brandM = ls[i].match(/BrandLogo brand="([a-z_]+)"/);
      const compM = ls[i].match(/icon = <([A-Za-z0-9]+)/);
      let customBg: string | null = null;
      let customText: string | null = null;
      for (let j = i + 1; j < Math.min(i + 5, ls.length); j++) {
        const bg = ls[j].match(/customBg = '([^']+)'/); if (bg) customBg = bg[1];
        const tx = ls[j].match(/customText = '([^']+)'/); if (tx) customText = tx[1];
        if (/break;/.test(ls[j])) break;
      }
      for (const p of pending) {
        coreIcons.set(p.type, {
          componente: brandM ? 'BrandLogo' : compM?.[1] ?? null,
          brand: brandM?.[1] ?? null,
          biblioteca: brandM ? 'svg proprio em NodeIcon.tsx, funcao BrandLogo' : 'lucide-react',
          badgeBgCustom: customBg,
          badgeTextCustom: customText,
          fonte: fonte('nodeIcon', p.linha),
          fonteIcone: fonte('nodeIcon', i + 1),
        });
      }
      pending = [];
    }
  }
}
// Icones estendidos, parse do mapa em extendedNodeIcons.tsx.
const extIcons = new Map<string, any>();
{
  const ls = lines('extendedNodeIcons');
  const toneLines: Record<string, { bg: string; text: string; linha: number }> = {};
  ls.forEach((l, i) => {
    const m = l.match(/^\s{2}(\w+): \{ bg: '([^']+)', text: '([^']+)' \}/);
    if (m) toneLines[m[1]] = { bg: m[2], text: m[3], linha: i + 1 };
  });
  ls.forEach((l, i) => {
    const m = l.match(/^\s{4}([a-z0-9_]+): make\(<([A-Za-z0-9]+)(?: brand="([a-z_]+)")?[^>]*\/>, '(\w+)'\)/);
    if (m) {
      extIcons.set(m[1], {
        componente: m[2],
        brand: m[3] ?? null,
        biblioteca: m[2] === 'BrandLogo' ? 'svg proprio em NodeIcon.tsx, funcao BrandLogo' : m[2] === 'CircleDotIcon' ? 'svg proprio em extendedNodeIcons.tsx' : 'lucide-react',
        tone: m[4],
        badgeBg: toneLines[m[4]]?.bg ?? null,
        badgeText: toneLines[m[4]]?.text ?? null,
        fonte: fonte('extendedNodeIcons', i + 1),
        fonteTone: fonte('extendedNodeIcons', toneLines[m[4]]?.linha ?? null),
      });
    }
  });
}
// Renderizadores estendidos por arquivo.
const rendererKeys: FileKey[] = [
  'extendedCardsMetaSocial', 'extendedCardsMetaInfra', 'extendedCardsChannelsTracking',
  'extendedCardsPagesEcomSaas', 'extendedCardsEmailSalesCsAiLaunch',
];
const renderers = new Map<string, any>();
for (const key of rendererKeys) {
  lines(key).forEach((l, i) => {
    const m = l.match(/^\s{2}([a-z0-9_]+): \(\{ spec \}\)/);
    if (m) renderers.set(m[1], { arquivo: FILES[key], linha: i + 1 });
  });
}

// Template visual: ordem real dos ramos em NodeCardBody.tsx, lida do fonte.
// Cada ramo so vale se nenhum ramo anterior capturou o tipo.
const FOOTER = ['metrics.visitors', 'metrics.conversionRate', 'metrics.revenue se maior que 0, senao metrics.cost se maior que 0, senao metrics.conversions'];
const VISUAL_BRANCHES: any[] = [
  { id: 'micro_stopwatch_delay', linha: 280, tipos: ['wait_delay'], metricasExibidas: ['metrics.visitors', 'metrics.conversionRate'], configLida: ['themeConfig.delayHours'] },
  { id: 'tiktok_9_16', linha: 306, tipos: ['tiktok_ads'], metricasExibidas: ['trafficConfig.ctr', 'trafficConfig.cpc', 'metrics.visitors', 'metrics.cost'], configLida: ['trafficConfig.utmCampaign', 'trafficConfig.cpc', 'trafficConfig.ctr'] },
  { id: 'youtube_16_9', linha: 352, tipos: ['youtube_ads'], metricasExibidas: ['trafficConfig.cpc', 'metrics.visitors', 'trafficConfig.ctr', 'metrics.cost'], configLida: ['trafficConfig.cpc', 'trafficConfig.ctr'] },
  { id: 'google_serp', linha: 388, tipos: ['google_ads', 'seo_organic'], metricasExibidas: ['trafficConfig.cpc', 'metrics.visitors', 'trafficConfig.ctr', 'metrics.cost'], configLida: ['trafficConfig.utmCampaign', 'trafficConfig.cpc', 'trafficConfig.ctr', 'url'] },
  { id: 'meta_sponsored_feed', linha: 450, tipos: ['meta_ads'], metricasExibidas: ['trafficConfig.ctr', 'trafficConfig.cpc', ...FOOTER], configLida: ['trafficConfig.utmCampaign', 'subtitle'] },
  { id: 'whatsapp_chat', linha: 509, tipos: ['whatsapp_blast', 'whatsapp_flow', 'whatsapp_group'], metricasExibidas: ['metrics.deliveryRate, metrics.bounceRate, metrics.optOutRate, so se definidos', ...FOOTER], configLida: ['whatsappConfig.owner', 'whatsappConfig.window24hActive', 'whatsappConfig.customerCondition', 'whatsappConfig.exactMessage', 'whatsappConfig.followUpDeadlineHours', 'whatsappConfig.nextStep'] },
  { id: 'audience_segment', linha: 581, tipos: ['audience_segment'], metricasExibidas: ['metrics.visitors'], configLida: ['subtitle'] },
  { id: 'whatsapp_reacao_positiva', linha: 605, tipos: ['wa_read', 'wa_link_click', 'wa_reply', 'msg_delivered', 'msg_audio_media', 'msg_emoji_positive', 'msg_saved_contact'], metricasExibidas: ['metrics.visitors', 'metrics.conversionRate'], configLida: ['subtitle'] },
  { id: 'pix', linha: 637, tipos: ['pix_generated', 'pix_expired'], metricasExibidas: ['metrics.visitors', 'metrics.conversionRate'], configLida: ['subtitle'] },
  { id: 'negativo_alerta', linha: 682, tipos: ['wa_no_reply', 'delivery_failed', 'opt_out', 'checkout_abandon', 'card_declined', 'no_show', 'lead_lost', 'msg_blocked', 'msg_spam', 'msg_objection', 'subscription_overdue', 'offer_sold_out', 'coupon_expired', 'plan_downgrade'], metricasExibidas: ['metrics.visitors', 'metrics.conversionRate'], configLida: ['subtitle'] },
  { id: 'automacao_maestro', linha: 724, tipos: ['auto_trigger', 'auto_wait', 'auto_condition', 'auto_action'], metricasExibidas: ['metrics.visitors'], configLida: ['automationConfig.enabled', 'automationConfig.triggerEvent', 'automationConfig.thresholdPercent', 'automationConfig.waitMinutes', 'automationConfig.conditionKind', 'automationConfig.actionKind', 'automationConfig.message', 'automationConfig.webhookUrl', 'automationConfig.targetNodeId'] },
  { id: 'condition_if', linha: 817, tipos: ['condition_if'], metricasExibidas: ['metrics.visitors'], configLida: ['themeConfig.splitRatioA', 'themeConfig.conditionExpr', 'subtitle'] },
  { id: 'email_inbox', linha: 850, tipos: ['email_blast', 'email_sequence', 'email_resend_unopened'], metricasExibidas: ['metrics.openRate', 'metrics.clickRate ou metrics.conversionRate', 'metrics.visitors', 'metrics.deliveryRate, metrics.bounceRate, metrics.optOutRate, so se definidos'], configLida: ['themeConfig.emailSubject', 'subtitle'] },
  { id: 'order_bump', linha: 897, tipos: ['order_bump'], metricasExibidas: ['metrics.visitors', 'metrics.conversionRate', 'metrics.revenue'], configLida: ['subtitle'] },
  { id: 'browser_window_page', linha: 931, categoria: 'page', metricasExibidas: FOOTER, configLida: ['url', 'subtitle', 'externalSource para brand de checkout'] },
  { id: 'purchase_receipt', linha: 985, tipos: ['purchase', 'contract_won', 'assisted_sale', 'subscription_mrr'], metricasExibidas: ['metrics.conversionRate ou rotulo MRR', 'metrics.revenue', 'metrics.visitors', 'metrics.avgTicket ou receita dividida por visitors'], configLida: ['subtitle'] },
  { id: 'refund', linha: 1037, tipos: ['refund_chargeback'], metricasExibidas: ['metrics.revenue com sinal negativo', 'metrics.visitors'], configLida: ['subtitle'] },
  { id: 'sales_call', linha: 1061, tipos: ['sdr_call', 'closer_meeting', 'proposal'], metricasExibidas: ['themeConfig.showRate', 'themeConfig.callDurationMin', ...FOOTER], configLida: ['themeConfig.showRate', 'themeConfig.callDurationMin', 'subtitle'] },
  { id: 'tech_terminal', linha: 1096, tipos: ['webhook_source', 'webhook_out', 'crm_tag'], metricasExibidas: ['metrics.visitors', 'metrics.conversionRate'], configLida: ['themeConfig.webhookEndpoint'] },
  { id: 'split_ab', linha: 1124, tipos: ['split_ab'], metricasExibidas: ['metrics.visitors'], configLida: ['themeConfig.splitRatioA'] },
  { id: 'sms_voice_lockscreen', linha: 1151, tipos: ['sms_push', 'voice_drop'], metricasExibidas: ['metrics.visitors', 'metrics.openRate', 'metrics.conversionRate'], configLida: ['themeConfig.emailSubject'] },
  { id: 'social_source', linha: 1206, tipos: ['affiliate', 'direct_social', 'manychat_dm', 'influencer_collab', 'native_ads', 'qr_offline'], metricasExibidas: FOOTER, configLida: ['trafficConfig.utmCampaign', 'subtitle'] },
  { id: 'milestone', linha: 1253, tipos: ['form_submit', 'add_to_cart', 'video_retention'], metricasExibidas: ['metrics.visitors', 'metrics.conversionRate'], configLida: ['subtitle'] },
  { id: 'lifecycle_trigger', linha: 1284, tipos: ['lead_anonymous', 'lead_cold', 'lead_engaged', 'lead_mql', 'lead_sql', 'lead_opportunity', 'customer_active', 'customer_vip', 'lead_dormant', 'msg_sent', 'msg_typing', 'msg_ask_later', 'support_queue', 'meeting_showup', 'followup_active', 'score_trigger', 'offer_lot_change'], metricasExibidas: ['metrics.visitors', 'metrics.conversionRate'], configLida: ['subtitle', 'offerState', 'slaConfig'] },
  { id: 'extended_preview', linha: 1336, estendido: true, metricasExibidas: FOOTER, configLida: ['nodeSpec, campos do spec do tipo', 'subtitle', 'offerState', 'slaConfig'] },
  { id: 'generic_fallback', linha: 1346, fallback: true, metricasExibidas: FOOTER, configLida: ['subtitle', 'offerState', 'slaConfig'] },
];
const PAGE_ANATOMY: Record<string, { id: string; linha: number }> = {
  vsl: { id: 'full_page_anatomy_vsl', linha: 1371 },
  presell: { id: 'full_page_anatomy_presell_quiz', linha: 1408 },
  quiz_interactive: { id: 'full_page_anatomy_presell_quiz', linha: 1408 },
  vip_group_page: { id: 'full_page_anatomy_vip_group', linha: 1442 },
  calendar_booking: { id: 'full_page_anatomy_calendar', linha: 1462 },
  ecommerce_cart: { id: 'full_page_anatomy_ecommerce', linha: 1493 },
  members_area: { id: 'full_page_anatomy_members', linha: 1518 },
  landing: { id: 'full_page_anatomy_landing', linha: 1540 },
  checkout: { id: 'full_page_anatomy_checkout', linha: 1565 },
  upsell: { id: 'full_page_anatomy_upsell', linha: 1611 },
  downsell: { id: 'full_page_anatomy_downsell', linha: 1633 },
  webinar_live: { id: 'full_page_anatomy_webinar_live', linha: 1648 },
  webinar_reg: { id: 'full_page_anatomy_webinar_reg', linha: 1673 },
  application: { id: 'full_page_anatomy_application', linha: 1693 },
  thank_you: { id: 'full_page_anatomy_thank_you', linha: 1712 },
};
function visualFor(item: any) {
  for (const b of VISUAL_BRANCHES) {
    const hit = b.tipos?.includes(item.type) || (b.categoria && item.category === b.categoria) || (b.estendido && extSet.has(item.type)) || b.fallback;
    if (!hit) continue;
    const out: any = {
      templateVisual: b.id,
      fonte: fonte('nodeCardBody', b.linha),
      metricasExibidasNoCard: b.metricasExibidas,
      configLidaNoCard: b.configLida,
    };
    if (b.id === 'browser_window_page') {
      const anatomy = PAGE_ANATOMY[item.type];
      out.anatomiaPagina = anatomy
        ? { id: anatomy.id, fonte: fonte('nodeCardBody', anatomy.linha) }
        : { id: 'full_page_anatomy_fallback_optin', fonte: fonte('nodeCardBody', 1726), nota: 'FullPageAnatomy nao tem ramo para este tipo, cai no retorno final comentado como optin' };
      if (extSet.has(item.type)) {
        out.rendererEstendidoInalcancavelPorEsteCaminho = true;
        out.nota = 'Categoria page e capturada no ramo browser_window_page, linha 931, antes do ramo extended_preview, linha 1336. O renderer dedicado existe, mas nao e alcancado por NodeCardBody para este tipo.';
      }
    }
    if (b.id === 'extended_preview') {
      const spec = EXTENDED_NODE_SPECS[item.type];
      out.kind = spec.kind;
      out.badgeTag = spec.badgeTag;
      out.accentTone = spec.accentTone;
      out.renderer = renderers.get(item.type) ?? null;
      out.fontePreview = fonte('extendedNodeCardPreview', 32);
    }
    return out;
  }
  return null;
}

// Conjuntos condicionais lidos de FunnelCanvas.tsx e funnelMath.ts.
const RICH_OPERATION_TYPES = ['whatsapp_blast', 'whatsapp_flow', 'whatsapp_group', 'wa_read', 'wa_link_click', 'wa_reply', 'wa_no_reply', 'delivery_failed', 'opt_out', 'voice_drop', 'proposal', 'sdr_call', 'closer_meeting', 'assisted_sale', 'audience_segment', 'crm_tag', 'lead_lost'];
const WA_CARD_TYPES = ['whatsapp_blast', 'whatsapp_flow', 'whatsapp_group'];
const AVG_TICKET_TYPES = ['purchase', 'order_bump', 'upsell', 'downsell', 'contract_won', 'assisted_sale', 'subscription_mrr', 'refund_chargeback'];
const PRODUCT_LINKABLE: string[] = funnelMathMod.PRODUCT_LINKABLE_NODE_TYPES ?? [];
const DASH_LEAD_TYPES = ['form_submit', 'optin', 'webinar_reg', 'application'];
const DASH_PURCHASE_TYPES = ['purchase', 'contract_won', 'assisted_sale', 'subscription_mrr', 'thank_you'];
const DASH_REVENUE_TYPES = ['purchase', 'order_bump', 'upsell', 'downsell', 'contract_won', 'assisted_sale', 'subscription_mrr'];

function configFor(item: any) {
  const especificos: any[] = [];
  const spec = EXTENDED_NODE_SPECS[item.type];
  if (spec) {
    especificos.push({
      bloco: 'nodeSpec',
      condicao: 'tipo estendido, getExtendedNodeSpec retorna definicao',
      campos: spec.fields,
      fonteSpec: fonte('extendedNodeSpecs', findLine('extendedNodeSpecs', new RegExp(`^  ${item.type}: \\{`))),
      fonteInspetor: fonte('nodeSpecInspector', 14),
      fonteDefault: fonte('extendedNodeSpecs', 782),
    });
  }
  if (item.isWhatsApp) {
    especificos.push({
      bloco: 'whatsappConfig',
      condicao: 'flag isWhatsApp verdadeira no catalogo, buildNewNode cria o objeto',
      campos: ['exactMessage', 'customerCondition', 'owner', 'window24hActive', 'followUpDeadlineHours', 'nextStep'],
      fonteTipo: fonte('types', 136),
      fonteCriacao: fonte('funnelCanvas', 1323),
    });
  }
  if (RICH_OPERATION_TYPES.includes(item.type)) {
    especificos.push({
      bloco: 'whatsappConfig no inspetor',
      condicao: 'tipo em RICH_OPERATION_TYPES',
      campos: ['exactMessage', 'customerCondition', 'owner', 'followUpDeadlineHours', 'nextStep', 'window24hActive'],
      fonteConjunto: fonte('funnelCanvas', 235),
      fonteInspetor: fonte('funnelCanvas', 5985),
    });
  }
  if (item.category === 'traffic') {
    especificos.push({
      bloco: 'trafficConfig',
      condicao: 'categoria traffic, buildNewNode cria o objeto',
      campos: ['utmSource', 'utmCampaign', 'cpc', 'ctr'],
      fonteTipo: fonte('types', 145),
      fonteCriacao: fonte('funnelCanvas', 1333),
      inspetorVisivel: !WA_CARD_TYPES.includes(item.type),
      fonteInspetor: fonte('funnelCanvas', 6819),
      notaInspetor: WA_CARD_TYPES.includes(item.type)
        ? 'Inspetor de trafego escondido para este tipo pela condicao category traffic e nao isWhatsAppNodeType'
        : 'Inspetor mostra utmCampaign, cpc e ctr. utmSource nao aparece nesse bloco do inspetor.',
    });
  }
  const theme: { campo: string; condicao: string; fonte: any }[] = [];
  if (['email_blast', 'email_sequence', 'email_resend_unopened'].includes(item.type)) theme.push({ campo: 'themeConfig.emailSubject', condicao: 'buildNewNode e inspetor para os 3 tipos de e-mail do nucleo', fonte: fonte('funnelCanvas', 1342) });
  if (item.type === 'sms_push') theme.push({ campo: 'themeConfig.emailSubject', condicao: 'inspetor usa o mesmo campo como Texto da Notificacao, sem default em buildNewNode', fonte: fonte('funnelCanvas', 6871) });
  if (item.type === 'wait_delay') theme.push({ campo: 'themeConfig.delayHours', condicao: 'buildNewNode e inspetor', fonte: fonte('funnelCanvas', 1348) });
  if (item.type === 'split_ab') theme.push({ campo: 'themeConfig.splitRatioA', condicao: 'buildNewNode e inspetor', fonte: fonte('funnelCanvas', 1350) });
  if (item.type === 'condition_if') theme.push({ campo: 'themeConfig.splitRatioA', condicao: 'buildNewNode e inspetor', fonte: fonte('funnelCanvas', 1352) }, { campo: 'themeConfig.conditionExpr', condicao: 'buildNewNode e inspetor', fonte: fonte('funnelCanvas', 1352) });
  if (['webhook_source', 'webhook_out', 'crm_tag'].includes(item.type)) theme.push({ campo: 'themeConfig.webhookEndpoint', condicao: 'so inspetor, sem default em buildNewNode', fonte: fonte('funnelCanvas', 6961) });
  if (item.category === 'sales' && !['contract_won', 'assisted_sale', 'subscription_mrr'].includes(item.type)) {
    theme.push({ campo: 'themeConfig.callDurationMin', condicao: 'categoria sales, fora contract_won, assisted_sale e subscription_mrr', fonte: fonte('funnelCanvas', 1354) });
    theme.push({ campo: 'themeConfig.showRate', condicao: 'categoria sales, fora contract_won, assisted_sale e subscription_mrr', fonte: fonte('funnelCanvas', 1354) });
  }
  if (theme.length) especificos.push({ bloco: 'themeConfig', campos: theme, fonteTipo: fonte('types', 155) });
  if (item.type.startsWith('auto_')) {
    const byType: Record<string, string[]> = {
      auto_trigger: ['enabled', 'triggerEvent', 'thresholdPercent'],
      auto_wait: ['enabled', 'waitMinutes'],
      auto_condition: ['enabled', 'conditionKind'],
      auto_action: ['enabled', 'actionKind', 'message', 'webhookUrl', 'targetNodeId'],
    };
    especificos.push({
      bloco: 'automationConfig',
      condicao: 'isAutomationNodeType',
      camposDefaultEmBuildNewNode: byType[item.type],
      camposDoTipoCompleto: ['enabled', 'triggerEvent', 'thresholdPercent', 'waitMinutes', 'conditionKind', 'actionKind', 'message', 'webhookUrl', 'targetNodeId', 'lastTriggeredAt'],
      fonteTipo: fonte('types', 182),
      fonteCriacao: fonte('funnelCanvas', 1359),
      fonteInspetor: fonte('funnelCanvas', 6090),
    });
  }
  if (['email_blast', 'email_sequence', 'email_resend_unopened', 'whatsapp_blast', 'sms_push'].includes(item.type)) {
    especificos.push({ bloco: 'metrics de entregabilidade no inspetor', campos: ['metrics.deliveryRate', 'metrics.bounceRate', 'metrics.optOutRate'], fonte: fonte('funnelCanvas', 6898) });
  }
  if (AVG_TICKET_TYPES.includes(item.type)) {
    especificos.push({ bloco: 'metrics.avgTicket no inspetor', campos: ['metrics.avgTicket'], fonte: fonte('funnelCanvas', 7154) });
  }
  if (PRODUCT_LINKABLE.includes(item.type)) {
    especificos.push({ bloco: 'productId', condicao: 'tipo em PRODUCT_LINKABLE_NODE_TYPES e existem produtos', campos: ['productId'], fonteConjunto: fonte('funnelMathDependencia', 1232), fonteInspetor: fonte('funnelCanvas', 7180) });
  }
  if (!especificos.length) {
    especificos.push({
      bloco: 'sem campo especifico alem do comum',
      condicao: 'nenhuma condicao de buildNewNode nem do inspetor condicional captura este tipo. Valem FunnelNode comum, metrics genericas, offerState, slaConfig e opsRules de esquemasComuns.',
      campos: [],
      fonteBuildNewNode: fonte('funnelCanvas', 1302),
    });
  }
  return especificos;
}

function metricsFor(item: any) {
  return {
    defaultConversionRate: item.defaultConversionRate,
    criacaoEmBuildNewNode: {
      visitors: item.category === 'traffic' ? 5000 : 0,
      conversions: item.category === 'traffic' ? 5000 : 0,
      conversionRate: item.defaultConversionRate,
      cost: item.category === 'traffic' ? 1500 : 0,
      revenue: 0,
      avgTicket: item.isRevenue ? 197 : null,
      openRate: item.isDispatch ? 78 : null,
      clickRate: item.isDispatch ? 26 : null,
      notaNull: 'null aqui significa undefined no fonte, campo nao criado',
      fonte: fonte('funnelCanvas', 1312),
    },
    camposNodeMetrics: ['visitors', 'conversions', 'conversionRate', 'cost', 'revenue', 'avgTicket opcional', 'openRate opcional', 'clickRate opcional', 'deliveryRate opcional', 'bounceRate opcional', 'optOutRate opcional'],
    fonteNodeMetrics: fonte('types', 122),
    inspetorGenerico: ['metrics.visitors', 'metrics.conversionRate', 'metrics.cost', 'metrics.revenue'],
    fonteInspetorGenerico: fonte('funnelCanvas', 7088),
    dashboard: {
      waterfallEListaPorEtapa: 'todo no com metrics.visitors maior que 0 entra, ordenado por x e depois visitors',
      canalRaiz: item.category === 'traffic' ? 'sim por categoria traffic, tambem entra no se nao tiver aresta de entrada' : 'so se nao tiver aresta de entrada',
      entraTotalTraffic: item.category === 'traffic' ? 'sim por categoria, somando metrics.visitors' : 'so se nao tiver aresta de entrada',
      entraTotalLeads: DASH_LEAD_TYPES.includes(item.type),
      entraTotalPurchases: DASH_PURCHASE_TYPES.includes(item.type) && (item.type !== 'thank_you' || item.category === 'page'),
      entraTotalRevenue: DASH_REVENUE_TYPES.includes(item.type),
      fonteDashboard: fonte('funnelDashboard', 66),
      fonteCalculo: fonte('funnelMathDependencia', 617),
    },
  };
}

const paletteByType = new Map<string, any[]>();
for (const g of PALETTE_SOURCE_GROUPS) {
  for (const t of g.types) {
    if (!paletteByType.has(t)) paletteByType.set(t, []);
    paletteByType.get(t)!.push({
      groupId: g.id,
      groupTitle: g.title,
      sections: (g.sections ?? []).filter((s: any) => s.types.includes(t)).map((s: any) => s.label),
    });
  }
}
const templateUse = new Map<string, any[]>();
for (const tpl of FUNNEL_TEMPLATES) {
  tpl.nodes.forEach((n: any, idx: number) => {
    if (!templateUse.has(n.type)) templateUse.set(n.type, []);
    templateUse.get(n.type)!.push({ templateId: tpl.id, nodeId: n.id, indiceNoTemplate: idx, labelInstancia: n.label, categoryInstancia: n.category, metricsInstancia: n.metrics });
  });
}
const blockUse = new Map<string, any[]>();
for (const blk of FUNNEL_BLOCKS) {
  blk.nodes.forEach((n: any) => {
    if (!blockUse.has(n.type)) blockUse.set(n.type, []);
    blockUse.get(n.type)!.push({ blockId: blk.id, blockTitle: blk.title, badgeTypeDoBloco: blk.badgeType, key: n.key, labelInstancia: n.label, defaultConversionRateInstancia: n.defaultConversionRate ?? null });
  });
}

const nodes = NODE_CATALOG.map((item: any, idx: number) => {
  const isExt = extSet.has(item.type);
  const catalogKey: FileKey = isExt ? 'extendedNodeCatalog' : 'types';
  const catalogLine = findLine(catalogKey, new RegExp(`\\{ type: '${item.type}',`));
  const union = isExt ? extUnionAll.find((x) => x.type === item.type) : coreUnion.find((x) => x.type === item.type);
  const spec = EXTENDED_NODE_SPECS[item.type] ?? null;
  const dims = funnelMathMod.getNodeDefaultDimensions({ type: item.type, category: item.category });
  const icon = isExt ? extIcons.get(item.type) ?? null : coreIcons.get(item.type) ?? null;
  return {
    indiceCatalogo: idx,
    type: item.type,
    label: item.label,
    shortDesc: item.shortDesc,
    categoria: item.category,
    categoriaLabel: CATEGORY_LABELS[item.category] ?? null,
    origem: isExt ? 'estendido' : 'nucleo',
    dominioNoCatalogo: catalogLine ? domainBefore(catalogKey, catalogLine) : null,
    flags: {
      isDispatch: item.isDispatch ?? null,
      isRevenue: item.isRevenue ?? null,
      isWhatsApp: item.isWhatsApp ?? null,
      notaNull: 'null significa flag nao declarada no item do catalogo',
    },
    camposConfigEspecificos: configFor(item),
    templateVisual: visualFor(item),
    dimensoesCard: {
      width: dims.width,
      height: dims.height,
      fonteDelegacao: fonte('nodeCardBody', 69),
      fonteCalculo: fonte('funnelMathDependencia', 1014),
      specWidthHeight: spec ? { width: spec.width, height: spec.height } : null,
    },
    metricas: metricsFor(item),
    icone: icon,
    specEstendido: spec
      ? { kind: spec.kind, badgeTag: spec.badgeTag, accentTone: spec.accentTone, width: spec.width, height: spec.height, qtdCampos: spec.fields.length, fonte: fonte('extendedNodeSpecs', findLine('extendedNodeSpecs', new RegExp(`^  ${item.type}: \\{`))) }
      : null,
    paleta: paletteByType.get(item.type) ?? [],
    usoEmTemplates: templateUse.get(item.type) ?? [],
    usoEmBlocos: blockUse.get(item.type) ?? [],
    blocosRecomendadosAposEsteNo: NODE_FLOW_RECOMMENDATIONS[item.type] ?? [],
    fontes: {
      catalogo: fonte(catalogKey, catalogLine),
      uniaoNodeTypeId: fonte(isExt ? 'extendedNodeTypes' : 'types', union?.linha ?? null),
      spec: spec ? fonte('extendedNodeSpecs', findLine('extendedNodeSpecs', new RegExp(`^  ${item.type}: \\{`))) : null,
      icone: icon?.fonte ?? null,
      rendererEstendido: renderers.get(item.type) ?? null,
    },
  };
});

function countBy(arr: any[], fn: (x: any) => string) {
  const out: Record<string, number> = {};
  for (const x of arr) out[fn(x)] = (out[fn(x)] ?? 0) + 1;
  return out;
}
function duplicates(arr: any[], keyFn: (x: any) => string, nameFn: (x: any) => string) {
  const m = new Map<string, string[]>();
  for (const x of arr) {
    const k = keyFn(x);
    if (!m.has(k)) m.set(k, []);
    m.get(k)!.push(nameFn(x));
  }
  return [...m.entries()].filter(([, v]) => v.length > 1).map(([chave, itens]) => ({ chave, qtd: itens.length, itens }));
}
const paletteEntries = PALETTE_SOURCE_GROUPS.flatMap((g: any) => g.types.map((t: string) => ({ type: t, groupId: g.id })));
const visualCounts = countBy(nodes, (n) => n.templateVisual.templateVisual);
const result: any = {
  meta: {
    titulo: 'Catalogo bruto de cards do Vektor, codigo final local',
    fonteRaiz: SRC,
    geradoPor: 'extrair-catalogo.mts, importando os modulos reais com tsx e parseando linhas dos componentes',
    regraTexto: 'Sem travessao gigante neste JSON. Labels de instancia de template que trazem esse sinal no fonte foram normalizados com virgula. Type, label e shortDesc do catalogo nao trazem esse sinal.',
    arquivosLidos: Object.entries(FILES).map(([apelido, arquivo]) => ({ apelido, arquivo, linhas: lines(apelido as FileKey).length })),
    notaDependencia: 'funnelMath.ts nao estava na lista pedida, mas NodeCardBody delega dimensoes para ele e o dashboard delega KPIs para ele. Foi lido so nesses pontos e citado como dependencia.',
  },
  esquemasComuns: {
    funnelNode: {
      campos: ['id', 'type', 'category', 'label', 'subtitle opcional', 'url opcional', 'x', 'y', 'metrics', 'externalSource opcional', 'whatsappConfig opcional', 'trafficConfig opcional', 'themeConfig opcional', 'opsRules opcional', 'subflow opcional', 'productId opcional', 'dossier opcional', 'coverAssetId opcional', 'media opcional', 'childFunnelId opcional', 'childFunnelRelation opcional', 'childFunnelSyncMode opcional', 'offerState opcional', 'slaConfig opcional', 'automationConfig opcional', 'nodeSpec opcional'],
      fonte: fonte('types', 357),
    },
    nodeCatalogItem: { campos: ['type', 'category', 'label', 'shortDesc', 'defaultConversionRate', 'isDispatch opcional', 'isRevenue opcional', 'isWhatsApp opcional'], fonte: fonte('types', 851) },
    nodeMetrics: { campos: ['visitors', 'conversions', 'conversionRate', 'cost', 'revenue', 'avgTicket opcional', 'openRate opcional', 'clickRate opcional', 'deliveryRate opcional', 'bounceRate opcional', 'optOutRate opcional'], fonte: fonte('types', 122) },
    whatsappConfig: { campos: ['exactMessage', 'customerCondition', 'owner', 'window24hActive', 'followUpDeadlineHours', 'nextStep'], fonte: fonte('types', 136) },
    trafficConfig: { campos: ['utmSource opcional', 'utmCampaign opcional', 'cpc opcional', 'ctr opcional'], fonte: fonte('types', 145) },
    themeConfig: { campos: ['emailSubject opcional', 'delayHours opcional', 'showRate opcional', 'callDurationMin opcional', 'webhookEndpoint opcional', 'splitRatioA opcional', 'conditionExpr opcional'], fonte: fonte('types', 155) },
    automationConfig: { campos: ['enabled', 'triggerEvent opcional', 'thresholdPercent opcional', 'waitMinutes opcional', 'conditionKind opcional', 'actionKind opcional', 'message opcional', 'webhookUrl opcional', 'targetNodeId opcional', 'lastTriggeredAt opcional'], fonte: fonte('types', 182) },
    nodeSpecField: { campos: ['key', 'label', 'type text, number, select ou boolean', 'placeholder opcional', 'suffix opcional', 'options opcional', 'defaultValue opcional'], fonte: fonte('extendedNodeSpecs', 6) },
    secoesGenericasDoInspetorNoCanvas: [
      { secao: 'Estado da Oferta e Produto, offerState', fonte: fonte('funnelCanvas', 6410) },
      { secao: 'Playbook e SLA, slaConfig', fonte: fonte('funnelCanvas', 6516) },
      { secao: 'Regras, Criterios e QA, opsRules', fonte: fonte('funnelCanvas', 6647) },
      { secao: 'Metricas genericas, visitors, conversionRate, cost, revenue', fonte: fonte('funnelCanvas', 7088) },
    ],
    dashboard: {
      abas: ['analytics', 'simulator', 'economics'],
      kpisExibidos: ['totalTraffic', 'totalLeads', 'totalPurchases', 'globalConversionRate', 'totalCost', 'totalRevenue', 'profit', 'profitMarginPct', 'acv', 'roas', 'cpl', 'bottleneckEdge'],
      fonte: fonte('funnelDashboard', 66),
      fonteKpisExibidos: fonte('funnelDashboard', 473),
      nota: 'Dashboard nao tem catalogo proprio de cards. Ele usa type, category e metrics dos nos do funil, com listas especiais de tipos no calculo de KPIs.',
    },
    canvas: {
      buildNewNode: fonte('funnelCanvas', 1302),
      paleta: fonte('funnelCanvas', 2934),
      nota: 'Canvas cria no a partir de NodeCatalogItem, com defaults de metrics e configs condicionais citados por no.',
    },
  },
  contagemReconciliada: {
    nodeCatalogTotal: NODE_CATALOG.length,
    nodeCatalogTiposUnicos: new Set(NODE_CATALOG.map((x: any) => x.type)).size,
    nucleo: {
      uniaoNodeTypeIdParseada: coreUnion.length,
      itensNoCatalogo: nodes.filter((n) => n.origem === 'nucleo').length,
      iconesCaseNoNodeIcon: coreIcons.size,
    },
    estendido: {
      uniaoExtendedNodeTypeIdParseada: extUnionAll.length,
      itensNoCatalogo: EXTENDED_NODE_CATALOG.length,
      specs: Object.keys(EXTENDED_NODE_SPECS).length,
      iconesNoMapaEstendido: extIcons.size,
      renderizadoresDedicados: renderers.size,
      camposNodeSpecTotal: Object.values(EXTENDED_NODE_SPECS).reduce((a: number, s: any) => a + s.fields.length, 0),
      kinds: countBy(Object.values(EXTENDED_NODE_SPECS), (s: any) => s.kind),
    },
    somaNucleoMaisEstendido: coreUnion.length + extUnionAll.length,
    categorias: countBy(NODE_CATALOG, (x: any) => x.category),
    categoriaLabels: CATEGORY_LABELS,
    flags: {
      isDispatch: NODE_CATALOG.filter((x: any) => x.isDispatch).length,
      isRevenue: NODE_CATALOG.filter((x: any) => x.isRevenue).length,
      isWhatsApp: NODE_CATALOG.filter((x: any) => x.isWhatsApp).length,
    },
    paleta: {
      grupos: PALETTE_SOURCE_GROUPS.length,
      entradasTotais: paletteEntries.length,
      tiposUnicos: new Set(paletteEntries.map((x) => x.type)).size,
      entradasRepetidasAlemDaPrimeira: paletteEntries.length - new Set(paletteEntries.map((x) => x.type)).size,
      gruposDetalhe: PALETTE_SOURCE_GROUPS.map((g: any) => ({ id: g.id, title: g.title, qtdTipos: g.types.length, badgeType: g.badgeType, badgeCategory: g.badgeCategory, sections: (g.sections ?? []).map((s: any) => ({ label: s.label, qtdTipos: s.types.length })) })),
      tiposDoCatalogoForaDaPaleta: NODE_CATALOG.filter((x: any) => !paletteByType.has(x.type)).map((x: any) => x.type),
      tiposDaPaletaForaDoCatalogo: [...paletteByType.keys()].filter((t) => !NODE_CATALOG.some((x: any) => x.type === t)),
    },
    templates: {
      qtd: FUNNEL_TEMPLATES.length,
      nosTotais: FUNNEL_TEMPLATES.reduce((a: number, t: any) => a + t.nodes.length, 0),
      tiposUnicosUsados: new Set(FUNNEL_TEMPLATES.flatMap((t: any) => t.nodes.map((n: any) => n.type))).size,
      detalhe: FUNNEL_TEMPLATES.map((t: any) => ({ id: t.id, name: t.name, category: t.category, nodeCountDeclarado: t.nodeCount, nosReais: t.nodes.length, edges: t.edges.length })),
    },
    blocos: {
      qtd: FUNNEL_BLOCKS.length,
      nosTotais: FUNNEL_BLOCKS.reduce((a: number, b: any) => a + b.nodes.length, 0),
      tiposUnicosUsados: new Set(FUNNEL_BLOCKS.flatMap((b: any) => b.nodes.map((n: any) => n.type))).size,
      badgeTypesUnicos: new Set(FUNNEL_BLOCKS.map((b: any) => b.badgeType)).size,
      detalhe: FUNNEL_BLOCKS.map((b: any) => ({ id: b.id, title: b.title, badgeType: b.badgeType, tag: b.tag, nos: b.nodes.length, edges: b.edges.length })),
    },
    recomendacoesDeFluxo: {
      chaves: Object.keys(NODE_FLOW_RECOMMENDATIONS).length,
      fonte: fonte('funnelBlocks', 1043),
    },
    templateVisualPorRamo: visualCounts,
    somaTemplateVisual: Object.values(visualCounts).reduce((a, b) => a + b, 0),
  },
  duplicadosNomeados: {
    typeNoCatalogo: duplicates(NODE_CATALOG, (x: any) => x.type, (x: any) => x.type),
    labelNoCatalogo: duplicates(NODE_CATALOG, (x: any) => x.label, (x: any) => x.type),
    shortDescNoCatalogo: duplicates(NODE_CATALOG, (x: any) => x.shortDesc, (x: any) => x.type),
    badgeTagEstendido: duplicates(Object.entries(EXTENDED_NODE_SPECS), ([, s]: any) => s.badgeTag, ([t]: any) => t),
    tiposEmMaisDeUmGrupoDaPaleta: duplicates(paletteEntries, (x: any) => x.type, (x: any) => x.groupId),
    iconeCompartilhadoPorMaisDeUmTipo: duplicates(nodes, (n: any) => `${n.icone?.componente ?? 'sem icone'}:${n.icone?.brand ?? ''}`, (n: any) => n.type),
    nota: 'Duplicado de paleta e de icone nao e duplicado de type. O catalogo tem 266 types unicos.',
  },
  divergenciasNomeadas: [
    {
      id: 'comentario_158_vs_168',
      fato: 'Comentarios no fonte falam em 158 nos estendidos e 12 dominios, mas a uniao, o catalogo, os specs, os icones e os renderizadores contam 168 tipos em 13 dominios numerados. A diferenca de 10 e o dominio 13, Infraestrutura e Contingencia Meta.',
      fontes: [fonte('types', 119), fonte('extendedNodeCardPreview', 14), fonte('extendedNodeTypes', 4), fonte('extendedNodeTypes', 175)],
    },
    {
      id: 'comentario_94_vs_98_nucleo',
      fato: 'Comentario em funnelBlocks fala em 94 NodeTypeId, mas a uniao do nucleo parseada conta 98 tipos antes de ExtendedNodeTypeId.',
      fontes: [fonte('funnelBlocks', 1041), fonte('types', 9)],
    },
    {
      id: 'page_estendido_renderer_inalcancavel',
      fato: '20 tipos estendidos de categoria page sao capturados pelo ramo browser_window_page antes do extended_preview. Eles tem spec, icone e renderer dedicado, mas em NodeCardBody caem na anatomia fallback comentada como optin.',
      tipos: nodes.filter((n) => n.templateVisual.rendererEstendidoInalcancavelPorEsteCaminho).map((n) => n.type),
      fontes: [fonte('nodeCardBody', 931), fonte('nodeCardBody', 1336), fonte('nodeCardBody', 1726)],
    },
    {
      id: 'offer_lot_change_lifecycle_inalcancavel',
      fato: 'offer_lot_change esta na lista lifecycle_trigger, mas e categoria page e e capturado antes pelo ramo browser_window_page.',
      tipos: ['offer_lot_change'],
      fontes: [fonte('nodeCardBody', 931), fonte('nodeCardBody', 1284)],
    },
    {
      id: 'whatsapp_tres_definicoes',
      fato: 'Flag isWhatsApp tem 19 tipos e cria whatsappConfig. Card whatsapp_chat tem so 3 tipos. Inspetor rico RICH_OPERATION_TYPES tem 17 tipos. Sao tres conjuntos diferentes.',
      flagIsWhatsApp: NODE_CATALOG.filter((x: any) => x.isWhatsApp).map((x: any) => x.type),
      cardWhatsappChat: WA_CARD_TYPES,
      inspetorRico: RICH_OPERATION_TYPES,
      fontes: [fonte('nodeCardBody', 65), fonte('funnelCanvas', 235), fonte('funnelCanvas', 1323)],
    },
    {
      id: 'revenue_tres_definicoes',
      fato: 'Flag isRevenue tem 16 tipos. KPI de receita do dashboard soma 7 tipos. Inspetor de avgTicket mostra 8 tipos. PRODUCT_LINKABLE_NODE_TYPES tem 11 tipos.',
      flagIsRevenue: NODE_CATALOG.filter((x: any) => x.isRevenue).map((x: any) => x.type),
      dashboardReceita: DASH_REVENUE_TYPES,
      inspetorAvgTicket: AVG_TICKET_TYPES,
      productLinkable: PRODUCT_LINKABLE,
      fontes: [fonte('funnelMathDependencia', 658), fonte('funnelCanvas', 7154), fonte('funnelMathDependencia', 1232)],
    },
    {
      id: 'generic_fallback_sem_tipo_do_catalogo',
      fato: 'O ramo generic_fallback existe no fim de NodeCardBody, mas nenhum dos 266 tipos do catalogo cai nele, porque os ramos anteriores e o extended_preview cobrem todos.',
      qtdNoCatalogo: visualCounts.generic_fallback ?? 0,
      fontes: [fonte('nodeCardBody', 1346)],
    },
  ],
  nos: nodes,
};

const clean = semTravessaoGigante(result);
const text = JSON.stringify(clean, null, 2) + '\n';
if (text.includes('—')) throw new Error('JSON ainda contem travessao gigante');
writeFileSync(OUT, text, 'utf8');
console.log(JSON.stringify({
  out: OUT,
  bytes: Buffer.byteLength(text),
  total: nodes.length,
  nucleo: nodes.filter((n) => n.origem === 'nucleo').length,
  estendido: nodes.filter((n) => n.origem === 'estendido').length,
  visualCounts,
}, null, 2));
