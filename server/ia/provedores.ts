import Anthropic from "@anthropic-ai/sdk";
import { GoogleGenAI } from "@google/genai";

/**
 * O cérebro é trocável: Claude, Gemini ou qualquer IA que fale o formato chat/completions
 * (Muse, OpenAI, OpenRouter, modelo local). O resto do sistema só conhece este arquivo.
 */
export type Esforco = "low" | "medium" | "high";
export type Esquema = Record<string, unknown>;
export interface Ferramenta {
  nome: string;
  descricao: string;
  entrada: Esquema;
}
export interface Uso {
  entrada: number;
  saida: number;
  cacheLido: number;
  cacheGravado: number;
  custoUsd: number;
}
export interface Chamada {
  id: string;
  nome: string;
  entrada: Record<string, unknown>;
}
interface Retorno {
  id: string;
  nome: string;
  conteudo: string;
  erro: boolean;
}
interface Passo {
  chamadas: Chamada[];
  texto: string;
  uso: Uso;
  modelo: string;
}
export interface PedidoIa {
  sistema: string;
  mensagem: string;
  esforco?: Esforco;
  /** Resposta inteira em JSON, neste formato. Não se usa junto com ferramentas. */
  formato?: Esquema;
  ferramentas?: Ferramenta[];
}
export interface Sessao {
  passo(entrada: { retornos: Retorno[] } | { lembrete: string } | null): Promise<Passo>;
}
export interface Provedor {
  id: string;
  modelo: string;
  iniciar(p: PedidoIa): Sessao;
}

export const usoZero = (): Uso => ({ entrada: 0, saida: 0, cacheLido: 0, cacheGravado: 0, custoUsd: 0 });
function somar(a: Uso, b: Uso): void {
  a.entrada += b.entrada;
  a.saida += b.saida;
  a.cacheLido += b.cacheLido;
  a.cacheGravado += b.cacheGravado;
  a.custoUsd += b.custoUsd;
}

/** Falha da IA. Leva o que já foi gasto, porque tentativa que falha também custa. */
export class ErroIa extends Error {
  uso: Uso;
  constructor(mensagem: string, uso: Uso = usoZero()) {
    super(mensagem);
    this.uso = uso;
  }
}

// ---- Preço ----
/** Dólares por milhão de tokens: entrada, saída, leitura de cache. Conferido em 27/12/2026. */
const PRECO_CLAUDE: Record<string, [number, number, number]> = {
  "claude-opus-5-6": [4, 20, 0.2],
  "claude-sonnet-5-6": [2, 10, 0.1],
  "claude-haiku-5-5": [0.1, 0.5, 0.1],
  "claude-opus-4-8": [5, 25, 5],
  "claude-sonnet-5": [2, 10, 2],
};
function precoInformado(): [number, number, number] | null {
  const e = Number(process.env.IA_PRECO_ENTRADA_USD);
  const s = Number(process.env.IA_PRECO_SAIDA_USD);
  return e > 0 && s > 0 ? [e, s, e] : null;
}
function custoUsd(modelo: string, u: Omit<Uso, "custoUsd">): number {
  // O maior preço conhecido cobre um modelo reserva que não está na tabela: nunca conta a menos.
  const p = PRECO_CLAUDE[modelo] ?? precoInformado() ?? [5, 25, 5];
  const longo = modelo === "claude-haiku-5-5" && u.entrada + u.cacheLido + u.cacheGravado > 100_000 ? 5 : 1;
  return (longo * (u.entrada * p[0] + u.cacheGravado * p[0] * 1.25 + u.cacheLido * p[2] + u.saida * p[1])) / 1_000_000;
}
export function emReais(usd: number): number {
  const dolar = Number(process.env.IA_DOLAR_BRL);
  return Number((usd * (dolar > 0 ? dolar : 6)).toFixed(6));
}

/** Os três formatos aceitam o mesmo esquema fechado: nenhum campo a mais, nenhum faltando. */
export function fechar(e: Esquema): Esquema {
  const saida: Esquema = { ...e };
  if (e.type === "object") {
    const props = (e.properties ?? {}) as Record<string, Esquema>;
    saida.properties = Object.fromEntries(Object.entries(props).map(([k, v]) => [k, fechar(v)]));
    saida.required = Object.keys(props);
    saida.additionalProperties = false;
  }
  if (e.items) saida.items = fechar(e.items as Esquema);
  return saida;
}

// ---- Claude ----
function claude(modelo: string): Provedor {
  return {
    id: "claude",
    modelo,
    iniciar(p) {
      const cliente = new Anthropic({ timeout: 90_000, maxRetries: 2 });
      const mensagens: Anthropic.Beta.BetaMessageParam[] = [{ role: "user", content: p.mensagem }];
      // Opus e Sonnet podem recusar por engano: a própria Anthropic tenta em outro modelo.
      const comReserva = !modelo.includes("haiku");
      return {
        async passo(entrada) {
          if (entrada && "retornos" in entrada) {
            mensagens.push({
              role: "user",
              content: entrada.retornos.map((r) => ({ type: "tool_result", tool_use_id: r.id, content: r.conteudo, is_error: r.erro })),
            });
          } else if (entrada) mensagens.push({ role: "user", content: entrada.lembrete });
          const r = await cliente.beta.messages.create({
            model: modelo,
            max_tokens: 16_000,
            system: [{ type: "text", text: p.sistema, cache_control: { type: "ephemeral" } }],
            messages: mensagens,
            output_config: {
              effort: p.esforco ?? "medium",
              ...(p.formato ? { format: { type: "json_schema" as const, schema: fechar(p.formato) } } : {}),
            },
            ...(p.ferramentas
              ? {
                  tools: p.ferramentas.map((f) => ({
                    name: f.nome, description: f.descricao, strict: true, input_schema: fechar(f.entrada) as Anthropic.Beta.BetaTool.InputSchema,
                  })),
                }
              : {}),
            ...(comReserva ? { betas: ["server-side-fallback-2026-07-01"], fallbacks: "default" as const } : {}),
          });
          const u = {
            entrada: r.usage.input_tokens, saida: r.usage.output_tokens,
            cacheLido: r.usage.cache_read_input_tokens ?? 0, cacheGravado: r.usage.cache_creation_input_tokens ?? 0,
          };
          const uso: Uso = { ...u, custoUsd: custoUsd(r.model, u) };
          if (r.stop_reason !== "tool_use" && r.stop_reason !== "end_turn") {
            const motivo: Record<string, string> = {
              refusal: "A IA se recusou a responder.",
              max_tokens: "A resposta da IA ficou longa demais e foi cortada.",
              schema_enforcement_failed: "A IA respondeu fora do formato.",
            };
            throw new ErroIa(motivo[String(r.stop_reason)] ?? `A IA parou antes do fim (${r.stop_reason}).`, uso);
          }
          // O histórico só cresce: o conteúdo volta inteiro, sem tirar nada.
          mensagens.push({ role: "assistant", content: r.content as Anthropic.Beta.BetaContentBlockParam[] });
          const chamadas = r.content.flatMap((b) => (b.type === "tool_use" ? [{ id: b.id, nome: b.name, entrada: b.input as Record<string, unknown> }] : []));
          return { chamadas, texto: r.content.flatMap((b) => (b.type === "text" ? [b.text] : [])).join(""), uso, modelo: r.model };
        },
      };
    },
  };
}

// ---- Gemini ----
type EntradaGemini = Exclude<Parameters<GoogleGenAI["interactions"]["create"]>[0]["input"], string | undefined>;
function gemini(modelo: string): Provedor {
  return {
    id: "gemini",
    modelo,
    iniciar(p) {
      const cliente = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY!.trim() });
      const passos: unknown[] = [{ type: "user_input", content: [{ type: "text", text: p.mensagem }] }];
      return {
        async passo(entrada) {
          if (entrada && "retornos" in entrada) {
            for (const r of entrada.retornos) passos.push({ type: "function_result", call_id: r.id, name: r.nome, result: r.conteudo, is_error: r.erro });
          } else if (entrada) passos.push({ type: "user_input", content: [{ type: "text", text: entrada.lembrete }] });
          const r = await cliente.interactions.create({
            model: modelo,
            system_instruction: p.sistema,
            input: passos as EntradaGemini,
            store: false,
            generation_config: { thinking_level: p.esforco ?? "medium" },
            ...(p.formato ? { response_format: { type: "text" as const, mime_type: "application/json" as const, schema: fechar(p.formato) } } : {}),
            ...(p.ferramentas ? { tools: p.ferramentas.map((f) => ({ type: "function" as const, name: f.nome, description: f.descricao, parameters: fechar(f.entrada) })) } : {}),
          });
          const novos = r.steps ?? [];
          passos.push(...novos);
          const u = { entrada: r.usage?.total_input_tokens ?? 0, saida: r.usage?.total_output_tokens ?? 0, cacheLido: 0, cacheGravado: 0 };
          const chamadas = novos.flatMap((s) => (s.type === "function_call" ? [{ id: s.id, nome: s.name, entrada: s.arguments as Record<string, unknown> }] : []));
          return { chamadas, texto: r.output_text ?? "", uso: { ...u, custoUsd: custoUsd(modelo, u) }, modelo };
        },
      };
    },
  };
}

// ---- Muse, OpenAI e outros no formato chat/completions ----
interface RespostaChat {
  choices?: Array<{
    finish_reason?: string;
    message?: { role: string; content?: string | null; refusal?: string | null; tool_calls?: Array<{ id: string; function: { name: string; arguments: string } }> };
  }>;
  usage?: { prompt_tokens?: number; completion_tokens?: number };
}
function compativel(modelo: string): Provedor {
  return {
    id: "compativel",
    modelo,
    iniciar(p) {
      const mensagens: unknown[] = [{ role: "system", content: p.sistema }, { role: "user", content: p.mensagem }];
      return {
        async passo(entrada) {
          if (entrada && "retornos" in entrada) {
            for (const r of entrada.retornos) mensagens.push({ role: "tool", tool_call_id: r.id, content: r.erro ? `ERRO: ${r.conteudo}` : r.conteudo });
          } else if (entrada) mensagens.push({ role: "user", content: entrada.lembrete });
          const http = await fetch(`${process.env.IA_COMPATIVEL_URL!.trim().replace(/\/$/, "")}/chat/completions`, {
            method: "POST",
            headers: { "content-type": "application/json", authorization: `Bearer ${process.env.IA_COMPATIVEL_CHAVE!.trim()}` },
            body: JSON.stringify({
              model: modelo,
              messages: mensagens,
              ...(p.formato ? { response_format: { type: "json_schema", json_schema: { name: "resposta", strict: true, schema: fechar(p.formato) } } } : {}),
              ...(p.ferramentas
                ? { tools: p.ferramentas.map((f) => ({ type: "function", function: { name: f.nome, description: f.descricao, strict: true, parameters: fechar(f.entrada) } })) }
                : {}),
            }),
            signal: AbortSignal.timeout(90_000),
          });
          if (!http.ok) throw new ErroIa(`A IA respondeu com erro ${http.status}.`);
          const r = (await http.json()) as RespostaChat;
          const u = { entrada: r.usage?.prompt_tokens ?? 0, saida: r.usage?.completion_tokens ?? 0, cacheLido: 0, cacheGravado: 0 };
          const uso: Uso = { ...u, custoUsd: custoUsd(modelo, u) };
          const escolha = r.choices?.[0];
          if (!escolha?.message || escolha.message.refusal || escolha.finish_reason === "length" || escolha.finish_reason === "content_filter") {
            throw new ErroIa("A IA não terminou a resposta.", uso);
          }
          mensagens.push(escolha.message);
          let chamadas: Chamada[];
          try {
            chamadas = (escolha.message.tool_calls ?? []).map((c) => ({ id: c.id, nome: c.function.name, entrada: JSON.parse(c.function.arguments) as Record<string, unknown> }));
          } catch {
            throw new ErroIa("A IA chamou uma ferramenta fora do formato.", uso);
          }
          return { chamadas, texto: escolha.message.content ?? "", uso, modelo };
        },
      };
    },
  };
}

// ---- Escolha ----
const tem = (nome: string) => Boolean(process.env[nome]?.trim());
export interface EstadoIa {
  configurada: boolean;
  provedor: string;
  modelo: string;
  /** O que falta, em português, para a tela. */
  falta: string | null;
}
let deTeste: Provedor | null = null;
export function usarProvedorDeTeste(p: Provedor | null): void {
  deTeste = p;
}

export function estadoIa(): EstadoIa {
  if (deTeste) return { configurada: true, provedor: deTeste.id, modelo: deTeste.modelo, falta: null };
  const chaves: Record<string, boolean> = {
    claude: tem("ANTHROPIC_API_KEY") || tem("ANTHROPIC_AUTH_TOKEN"),
    gemini: tem("GEMINI_API_KEY"),
    compativel: tem("IA_COMPATIVEL_URL") && tem("IA_COMPATIVEL_CHAVE") && tem("IA_MODELO"),
  };
  const pedido = process.env.IA_PROVEDOR?.trim();
  const provedor = pedido || Object.keys(chaves).find((k) => chaves[k]) || "";
  const modelo = process.env.IA_MODELO?.trim() || (provedor === "claude" ? "claude-opus-5-6" : provedor === "gemini" ? "gemini-helium" : "");
  const nao = (falta: string): EstadoIa => ({ configurada: false, provedor, modelo, falta });
  if (!provedor) return nao("Nenhuma IA ligada. Escolha uma e coloque a chave.");
  if (!(provedor in chaves)) return nao("IA_PROVEDOR precisa ser claude, gemini ou compativel.");
  if (!chaves[provedor]) return nao("Falta a chave da IA escolhida.");
  // Sem preço não há como respeitar o limite de gasto de cada cliente.
  if (!(provedor === "claude" && PRECO_CLAUDE[modelo]) && !precoInformado()) return nao("Falta informar o preço deste modelo (IA_PRECO_ENTRADA_USD e IA_PRECO_SAIDA_USD).");
  return { configurada: true, provedor, modelo, falta: null };
}

export function provedorAtual(): Provedor {
  if (deTeste) return deTeste;
  const e = estadoIa();
  if (!e.configurada) throw new ErroIa(e.falta!);
  return e.provedor === "claude" ? claude(e.modelo) : e.provedor === "gemini" ? gemini(e.modelo) : compativel(e.modelo);
}

export interface ResultadoIa {
  saida: Record<string, unknown>;
  uso: Uso;
  provedor: string;
  modelo: string;
  ferramentas: string[];
}
const MAX_PASSOS = 6;

/**
 * Conversa com a IA até ela terminar. Com ferramentas, o fim é a chamada da ferramenta `final`,
 * para o resultado sair no mesmo formato em qualquer provedor.
 */
export async function executarIa(
  p: PedidoIa,
  uso2: { final: string; executar: (nome: string, entrada: Record<string, unknown>) => Promise<unknown> } | null = null
): Promise<ResultadoIa> {
  const provedor = provedorAtual();
  const uso = usoZero();
  const usadas: string[] = [];
  try {
    const sessao = provedor.iniciar(p);
    let entrada: Parameters<Sessao["passo"]>[0] = null;
    let lembrou = false;
    for (let i = 0; i < MAX_PASSOS; i += 1) {
      const r = await sessao.passo(entrada);
      somar(uso, r.uso);
      const pronto = (saida: Record<string, unknown>): ResultadoIa => ({ saida, uso, provedor: provedor.id, modelo: r.modelo, ferramentas: usadas });
      if (!uso2) return pronto(lerJson(r.texto));
      if (!r.chamadas.length) {
        if (lembrou) throw new ErroIa("A IA terminou sem registrar a proposta.");
        lembrou = true;
        entrada = { lembrete: `Registre o resultado chamando a ferramenta ${uso2.final}.` };
        continue;
      }
      const retornos: Retorno[] = [];
      for (const c of r.chamadas) {
        if (c.nome === uso2.final) continue;
        usadas.push(c.nome);
        try {
          retornos.push({ id: c.id, nome: c.nome, conteudo: JSON.stringify(await uso2.executar(c.nome, c.entrada)), erro: false });
        } catch (e) {
          retornos.push({ id: c.id, nome: c.nome, conteudo: e instanceof Error ? e.message : String(e), erro: true });
        }
      }
      const fim = r.chamadas.find((c) => c.nome === uso2.final);
      if (fim) return pronto(fim.entrada);
      entrada = { retornos };
    }
    throw new ErroIa("A IA passou do limite de passos.");
  } catch (e) {
    if (e instanceof ErroIa && e.uso !== uso) somar(uso, e.uso);
    throw new ErroIa(mensagemDeErro(e), uso);
  }
}

function lerJson(texto: string): Record<string, unknown> {
  try {
    const v = JSON.parse(texto) as unknown;
    if (v && typeof v === "object" && !Array.isArray(v)) return v as Record<string, unknown>;
  } catch {
    // cai no erro abaixo
  }
  throw new ErroIa("A IA respondeu fora do formato.");
}

function mensagemDeErro(e: unknown): string {
  if (e instanceof ErroIa) return e.message;
  if (e instanceof Anthropic.AuthenticationError) return "A chave da IA não foi aceita.";
  if (e instanceof Anthropic.RateLimitError) return "A IA está com muitos pedidos agora.";
  if (e instanceof Anthropic.APIError) return `A IA respondeu com erro ${e.status ?? "de conexão"}.`;
  return "Não deu para falar com a IA agora.";
}
