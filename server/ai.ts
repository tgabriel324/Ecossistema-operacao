import { GoogleGenAI } from "@google/genai";
import type { ClientBrain, ScriptTestCase, Tenant } from "../shared/types.ts";

export const ACTIVE_MODEL = "gemini-helium";

let cachedClient: GoogleGenAI | null = null;

export function isAiConfigured(): boolean {
  return Boolean(process.env.GEMINI_API_KEY?.trim());
}

function getClient(): GoogleGenAI {
  const apiKey = process.env.GEMINI_API_KEY?.trim();
  if (!apiKey) {
    throw new Error("GEMINI_API_KEY nao configurada. Configure a chave no painel Settings > Secrets para executar chamadas reais de IA.");
  }
  if (!cachedClient) {
    cachedClient = new GoogleGenAI({
      apiKey,
      httpOptions: { headers: { "User-Agent": "aistudio-build" } },
    });
  }
  return cachedClient;
}

export async function generateStructuredJson<T>(params: {
  systemInstruction: string;
  prompt: string;
  schema: Record<string, unknown>;
  thinkingLevel?: "low" | "medium" | "high";
}): Promise<{ data: T; estimatedTokens: number; estimatedCostBrl: number }> {
  const ai = getClient();
  const interaction = await ai.interactions.create({
    model: ACTIVE_MODEL,
    system_instruction: params.systemInstruction,
    input: params.prompt,
    store: false,
    generation_config: {
      thinking_level: params.thinkingLevel ?? "low",
    },
    response_format: {
      type: "text",
      mime_type: "application/json",
      schema: params.schema,
    },
  });

  const text = interaction.output_text?.trim();
  if (!text) {
    throw new Error("A IA nao retornou conteudo estruturado valido.");
  }
  const data = JSON.parse(text) as T;
  const approxTokens = Math.max(250, Math.round((params.prompt.length + text.length) / 3.5));
  const approxCostBrl = Number(((approxTokens / 1000) * 0.008).toFixed(4));
  return { data, estimatedTokens: approxTokens, estimatedCostBrl: approxCostBrl };
}

export function validateStructuredAiOutput<T extends Record<string, unknown>>(
  rawJson: string,
  requiredFields: string[]
): { ok: true; data: T } | { ok: false; error: string } {
  try {
    const parsed = JSON.parse(rawJson) as unknown;
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
      return { ok: false, error: "Saída da IA não é um objeto JSON." };
    }
    const obj = parsed as Record<string, unknown>;
    const missing = requiredFields.filter((f) => obj[f] === undefined || obj[f] === null);
    if (missing.length > 0) {
      return { ok: false, error: `Campos obrigatórios ausentes: ${missing.join(", ")}` };
    }
    return { ok: true, data: obj as T };
  } catch {
    return { ok: false, error: "JSON estruturado inválido." };
  }
}

export async function aiDiagnoseClient(
  tenant: Tenant,
  brain: ClientBrain,
  siteChecks: Record<string, unknown>
) {
  return generateStructuredJson<{
    resumoExecutivo: string;
    roadmap: Array<{ prioridade: "alta" | "media" | "baixa"; acao: string; impacto: string; frente: string }>;
  }>({
    systemInstruction:
      "Voce e um estrategista senior da Nyroh. Escreva em portugues direto, sem jargao, sem inventar metricas que nao estao nos dados recebidos. Foque em dinheiro, conversao local e rastreamento.",
    prompt: `Empresa: ${tenant.nome} (${tenant.nicho}, ${tenant.cidade}).
Servicos: ${brain.servicos.join(", ")}.
Faixa de preco: ${brain.faixaPreco}.
Provas declaradas: ${brain.provasAvaliacoes.join(" | ")}.
Resultado tecnico real do script diagnostico-site: ${JSON.stringify(siteChecks)}.
Retorne um resumo executivo curto e um roadmap de 3 a 5 acoes priorizadas.`,
    schema: {
      type: "object",
      properties: {
        resumoExecutivo: { type: "string" },
        roadmap: {
          type: "array",
          items: {
            type: "object",
            properties: {
              prioridade: { type: "string", enum: ["alta", "media", "baixa"] },
              acao: { type: "string" },
              impacto: { type: "string" },
              frente: { type: "string" },
            },
            required: ["prioridade", "acao", "impacto", "frente"],
          },
        },
      },
      required: ["resumoExecutivo", "roadmap"],
    },
  });
}

export async function aiExtractBrain(rawNotes: string, tenant: Tenant) {
  return generateStructuredJson<{
    servicos: string[];
    faixaPreco: string;
    cidadesBairros: string[];
    capacidadeDiaria: string;
    horarios: string;
    garantia: string;
    tomDeVoz: string;
    nuncaPrometer: string[];
    objecoesRespostas: Array<{ objecao: string; resposta: string }>;
  }>({
    systemInstruction:
      "Extraia dados estruturados para o Cerebro do Cliente da Nyroh. Nunca invente numeros ou garantias ausentes nas notas do cliente.",
    prompt: `Empresa: ${tenant.nome} (${tenant.cidade}).\nNotas brutas do onboarding:\n${rawNotes}`,
    schema: {
      type: "object",
      properties: {
        servicos: { type: "array", items: { type: "string" } },
        faixaPreco: { type: "string" },
        cidadesBairros: { type: "array", items: { type: "string" } },
        capacidadeDiaria: { type: "string" },
        horarios: { type: "string" },
        garantia: { type: "string" },
        tomDeVoz: { type: "string" },
        nuncaPrometer: { type: "array", items: { type: "string" } },
        objecoesRespostas: {
          type: "array",
          items: {
            type: "object",
            properties: {
              objecao: { type: "string" },
              resposta: { type: "string" },
            },
            required: ["objecao", "resposta"],
          },
        },
      },
      required: ["servicos", "faixaPreco", "cidadesBairros", "horarios", "tomDeVoz", "nuncaPrometer"],
    },
  });
}

export async function aiGenerateSocialPack(tenant: Tenant, brain: ClientBrain) {
  return generateStructuredJson<{
    pecas: Array<{
      tipo: "reels_roteiro" | "carrossel" | "post";
      titulo: string;
      resumo: string;
      conteudo: string;
    }>;
  }>({
    systemInstruction:
      "Crie 3 pecas de social media realistas para negocio local brasileiro usando SOMENTE fatos do Cerebro do Cliente. Nunca use promessas proibidas.",
    prompt: `Empresa: ${tenant.nome} (${tenant.cidade}).
Servicos: ${brain.servicos.join(", ")}.
Tom de voz: ${brain.tomDeVoz}.
Diferenciais: ${brain.diferenciais.join("; ")}.
Nunca prometer: ${brain.nuncaPrometer.join("; ")}.
Gere 1 roteiro de Reels de 45s (gravavel no celular), 1 carrossel de 5 slides e 1 post direto de prova/autoridade com CTA pro WhatsApp.`,
    schema: {
      type: "object",
      properties: {
        pecas: {
          type: "array",
          items: {
            type: "object",
            properties: {
              tipo: { type: "string", enum: ["reels_roteiro", "carrossel", "post"] },
              titulo: { type: "string" },
              resumo: { type: "string" },
              conteudo: { type: "string" },
            },
            required: ["tipo", "titulo", "resumo", "conteudo"],
          },
        },
      },
      required: ["pecas"],
    },
  });
}

export async function aiGenerateSiteCopy(tenant: Tenant, brain: ClientBrain) {
  return generateStructuredJson<{
    titulo: string;
    resumo: string;
    conteudo: string;
  }>({
    systemInstruction:
      "Escreva estrutura de landing page local de alta conversao (H1, subheadline, 3 secoes curtas, FAQ, CTA WhatsApp). Proibido inventar numeros ou quebrar regras do Cerebro.",
    prompt: `Empresa: ${tenant.nome} (${tenant.cidade}).
Servicos: ${brain.servicos.join(", ")}.
Bairros: ${brain.cidadesBairros.join(", ")}.
Preco: ${brain.faixaPreco}.
Garantia: ${brain.garantia}.
Nunca prometer: ${brain.nuncaPrometer.join("; ")}.`,
    schema: {
      type: "object",
      properties: {
        titulo: { type: "string" },
        resumo: { type: "string" },
        conteudo: { type: "string" },
      },
      required: ["titulo", "resumo", "conteudo"],
    },
  });
}

export async function aiGenerateTrafficAds(tenant: Tenant, brain: ClientBrain) {
  return generateStructuredJson<{
    nomeCampanha: string;
    canal: "Meta Ads" | "Google Search";
    orcamentoDiarioSugeridoBrl: number;
    conceitoPrincipal: string;
    copyAnuncio: string;
    palavrasNegativas: string[];
    justificativa: string;
  }>({
    systemInstruction:
      "Crie rascunho de campanha local pausada (nunca ativa sem aprovacao humana). Respeite todas as restricoes do Cerebro do Cliente.",
    prompt: `Empresa: ${tenant.nome} (${tenant.nicho}, ${tenant.cidade}).
Servicos: ${brain.servicos.join(", ")}.
Objecoes: ${brain.objecoesRespostas.map((o) => o.objecao).join(", ")}.
Nunca prometer: ${brain.nuncaPrometer.join("; ")}.`,
    schema: {
      type: "object",
      properties: {
        nomeCampanha: { type: "string" },
        canal: { type: "string", enum: ["Meta Ads", "Google Search"] },
        orcamentoDiarioSugeridoBrl: { type: "number" },
        conceitoPrincipal: { type: "string" },
        copyAnuncio: { type: "string" },
        palavrasNegativas: { type: "array", items: { type: "string" } },
        justificativa: { type: "string" },
      },
      required: ["nomeCampanha", "canal", "orcamentoDiarioSugeridoBrl", "conceitoPrincipal", "copyAnuncio", "justificativa"],
    },
  });
}

export async function aiDraftWhatsappReply(
  tenant: Tenant,
  brain: ClientBrain,
  history: Array<{ autor: string; texto: string }>
) {
  return generateStructuredJson<{
    resposta: string;
    classificacao: "frio" | "morno" | "quente" | "risco";
    precisaHumano: boolean;
    motivo: string;
  }>({
    systemInstruction: `Voce e o gestor digital de atendimento de ${tenant.nome}.
Tom: ${brain.tomDeVoz}.
So pode responder sozinho: ${brain.podeResponderSozinho.join("; ")}.
Exige aprovacao humana: ${brain.exigeAprovacao.join("; ")}.
NUNCA prometa: ${brain.nuncaPrometer.join("; ")}.
Seja honesto, nunca diga que e humano se perguntarem.`,
    prompt: `Historico da conversa:\n${history.map((m) => `${m.autor}: ${m.texto}`).join("\n")}\nGere a proxima resposta curta e natural para WhatsApp.`,
    schema: {
      type: "object",
      properties: {
        resposta: { type: "string" },
        classificacao: { type: "string", enum: ["frio", "morno", "quente", "risco"] },
        precisaHumano: { type: "boolean" },
        motivo: { type: "string" },
      },
      required: ["resposta", "classificacao", "precisaHumano", "motivo"],
    },
  });
}

export async function aiAutocreateScript(problema: string) {
  return generateStructuredJson<{
    nome: string;
    frente: string;
    descricao: string;
    codigo: string;
    testes: ScriptTestCase[];
  }>({
    systemInstruction: `Voce e o Arquiteto da Nyroh. Crie um script JavaScript PURO, curto (10-45 linhas), deterministico e SEM efeitos colaterais para rodar numa sandbox isolada.
REGRAS CRITICAS:
- Defina exatamente: function executar(entrada) { ... return { ok: true/false, ... }; }
- PROIBIDO usar require, import, process, fs, fetch, eval, Function, globalThis.
- Retorne sempre um objeto JSON com chave booleana "ok".
- Forneca 2 testes: 1 caso bom (esperadoOk: true) e 1 caso ruim (esperadoOk: false).`,
    prompt: `Tarefa mecanica repetida para transformar em script barato:\n${problema}`,
    thinkingLevel: "medium",
    schema: {
      type: "object",
      properties: {
        nome: { type: "string" },
        frente: { type: "string" },
        descricao: { type: "string" },
        codigo: { type: "string" },
        testes: {
          type: "array",
          items: {
            type: "object",
            properties: {
              nome: { type: "string" },
              entrada: { type: "object", properties: { valor: { type: "string" }, numero: { type: "number" } } },
              esperadoOk: { type: "boolean" },
            },
            required: ["nome", "entrada", "esperadoOk"],
          },
        },
      },
      required: ["nome", "frente", "descricao", "codigo", "testes"],
    },
  });
}
