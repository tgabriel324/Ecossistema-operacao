import type { ClientBrain, ScriptTestCase, Tenant } from "../shared/types.ts";
import { logAudit } from "./db.ts";
import { exigirSaldo, lancarGasto } from "./ia/gasto.ts";
import { emReais, ErroIa, executarIa, type Esforco, type Esquema } from "./ia/provedores.ts";

/** Pede um JSON à IA escolhida. Sem cliente, o gasto é da própria Nyroh e fica na auditoria. */
async function gerarJson<T>(params: { acao: string; tenant: Tenant | null; systemInstruction: string; prompt: string; schema: Esquema; esforco?: Esforco }): Promise<{ data: T; custoBrl: number }> {
  const t = params.tenant;
  const anotar = (uso: ErroIa["uso"]): number => {
    if (t) return lancarGasto(t.id, params.acao, uso);
    const custoBrl = emReais(uso.custoUsd);
    logAudit({ tenantId: null, autorId: "sistema", autorNome: "IA", autorRole: "sistema", acao: "ia_uso_interno", entidade: "ia", entidadeId: params.acao, depois: { custoBrl }, motivo: params.acao });
    return custoBrl;
  };
  if (t) exigirSaldo(t.id);
  try {
    const r = await executarIa({ sistema: params.systemInstruction, mensagem: params.prompt, formato: params.schema, esforco: params.esforco ?? "medium" });
    return { data: r.saida as T, custoBrl: anotar(r.uso) };
  } catch (e) {
    if (e instanceof ErroIa) anotar(e.uso);
    throw e;
  }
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
  return gerarJson<{
    resumoExecutivo: string;
    roadmap: Array<{ prioridade: "alta" | "media" | "baixa"; acao: string; impacto: string; frente: string }>;
  }>({
    acao: "Diagnóstico e plano",
    tenant,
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
  return gerarJson<{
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
    acao: "Ficha a partir das notas",
    tenant,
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
  return gerarJson<{
    pecas: Array<{
      tipo: "reels_roteiro" | "carrossel" | "post";
      titulo: string;
      resumo: string;
      conteudo: string;
    }>;
  }>({
    acao: "Lote de peças",
    tenant,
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
  return gerarJson<{
    titulo: string;
    resumo: string;
    conteudo: string;
  }>({
    acao: "Texto do site",
    tenant,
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
  return gerarJson<{
    nomeCampanha: string;
    canal: "Meta Ads" | "Google Search";
    orcamentoDiarioSugeridoBrl: number;
    conceitoPrincipal: string;
    copyAnuncio: string;
    palavrasNegativas: string[];
    justificativa: string;
  }>({
    acao: "Rascunho de campanha",
    tenant,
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

export async function aiAutocreateScript(problema: string) {
  return gerarJson<{
    nome: string;
    frente: string;
    descricao: string;
    codigo: string;
    testes: ScriptTestCase[];
  }>({
    acao: "Script candidato",
    tenant: null,
    systemInstruction: `Voce e o Arquiteto da Nyroh. Crie um script JavaScript PURO, curto (10-45 linhas), deterministico e SEM efeitos colaterais para rodar numa sandbox isolada.
REGRAS CRITICAS:
- Defina exatamente: function executar(entrada) { ... return { ok: true/false, ... }; }
- PROIBIDO usar require, import, process, fs, fetch, eval, Function, globalThis.
- Retorne sempre um objeto JSON com chave booleana "ok".
- Forneca 2 testes: 1 caso bom (esperadoOk: true) e 1 caso ruim (esperadoOk: false).`,
    prompt: `Tarefa mecanica repetida para transformar em script barato:\n${problema}`,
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
