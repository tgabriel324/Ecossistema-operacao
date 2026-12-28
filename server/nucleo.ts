import type { DatabaseSync } from "node:sqlite";
import type { ApprovalItem, EstadoNucleo } from "../shared/types.ts";
import { ErroAprovacao, pedirAprovacao } from "./aprovacoes.ts";
import { getDb, runInTransaction } from "./db.ts";

/**
 * Ponte do app com o núcleo (services/nucleo), onde moram preço, regra e os agentes.
 * O app nunca decide preço sozinho: sem núcleo, a ação para e avisa.
 */
export class NucleoFora extends Error {
  constructor(motivo = "O núcleo está desligado. Nada foi feito, tente de novo em instantes.") {
    super(motivo);
  }
}

class NucleoRecusou extends Error {
  status: number;
  constructor(status: number, mensagem: string) {
    super(mensagem);
    this.status = status;
  }
}

export function nucleoConfigurado(): boolean {
  return Boolean(process.env.NYROH_NUCLEO_URL?.trim() && process.env.NYROH_NUCLEO_SEGREDO?.trim());
}

async function chamar<T>(metodo: "GET" | "POST", rota: string, corpo?: unknown): Promise<T> {
  if (!nucleoConfigurado()) throw new NucleoFora();
  let r: Response;
  try {
    r = await fetch(process.env.NYROH_NUCLEO_URL!.trim().replace(/\/$/, "") + rota, {
      method: metodo,
      headers: { "content-type": "application/json", "x-nyroh-chave": process.env.NYROH_NUCLEO_SEGREDO!.trim() },
      body: corpo === undefined ? undefined : JSON.stringify(corpo),
      signal: AbortSignal.timeout(15_000),
    });
  } catch {
    throw new NucleoFora();
  }
  const dados = (await r.json().catch(() => ({}))) as T & { erro?: string };
  if (r.status === 401) throw new NucleoFora("A chave do núcleo não confere.");
  if (!r.ok) throw new NucleoRecusou(r.status, dados.erro || `O núcleo respondeu ${r.status}.`);
  return dados;
}

// ---- Leitura e regra ----
export interface Fonte {
  versao: number;
  hash: string;
  mensal_centavos: number;
  unico_centavos: number;
  sla_minutos: number;
  fidelidade_meses: number;
  suporte_inicio_hora: number;
  suporte_fim_hora: number;
}

/** Sem cache: preço cobrado é sempre o que vale agora no núcleo. */
export async function lerFonte(): Promise<Fonte> {
  const f = await chamar<Fonte>("GET", "/fonte");
  for (const v of [f.mensal_centavos, f.unico_centavos]) {
    if (!Number.isSafeInteger(v) || v <= 0) throw new NucleoFora("O núcleo devolveu um preço inválido.");
  }
  return f;
}

export interface ValoresCerebro {
  valores: Record<string, { valor: unknown; camada: string }>;
  conflitos: Array<{ chave: string; [k: string]: unknown }>;
}
export const resolverCerebro = (corpo: {
  nicho_id: string;
  cliente_id: string;
  mae?: Record<string, unknown>;
  nicho?: Record<string, unknown>;
  cliente?: Record<string, unknown>;
}) => chamar<ValoresCerebro>("POST", "/cerebro/resolver", corpo);

export const classificarNoNucleo = (texto: string, ultimaMensagemEm: string) =>
  chamar<{ classificacao: Record<string, unknown>; opt_out: boolean }>("POST", "/whatsapp/classificar", { texto, ultima_mensagem_em: ultimaMensagemEm });

export const backupNucleo = () => chamar<{ backup: string; sha256: string }>("POST", "/backup");

// ---- Fila de saída ----
interface Resultado {
  decisoes: Array<{ id: number; agente: string; decisao: string; motivo: string; tipo: string; cliente_id: string }>;
  pedidos: Array<{ id: string; acao: string; agente: string; descricao: string; cliente_id: string; valor_centavos: number | null; evento_json: string | null }>;
  avisos: unknown[];
}
interface Evento {
  id: string;
  tipo: string;
  tenant_id: string | null;
  payload_json: string;
  tentativas: number;
}

/** Eventos que o próprio app resolve, sem passar pelo núcleo. Quem trata devolve o que fez. */
type TratadorLocal = (tenantId: string, payload: Record<string, unknown>) => Promise<Record<string, unknown>>;
const locais = new Map<string, TratadorLocal>();
export function tratarNoApp(tipo: string, fn: TratadorLocal): void {
  locais.set(tipo, fn);
}
// Conversa de quem compra do nosso cliente. O gestor-cliente do núcleo cuida da venda da própria Nyroh.
tratarNoApp("cliente.respondeu", async () => ({ local: "conversa guardada" }));

const MAX_TENTATIVAS = 8;
const TIPO_POR_ACAO: Record<string, { tipo: ApprovalItem["tipo"]; titulo: string }> = {
  fechar_negocio: { tipo: "fechar", titulo: "Fechar negócio com este cliente?" },
  gastar: { tipo: "gastar", titulo: "Liberar este gasto?" },
  enviar_externo: { tipo: "mensagem_sensivel", titulo: "Enviar para fora?" },
  apagar: { tipo: "apagar", titulo: "Apagar isto?" },
};
/** Quase todos têm o mesmo nome na tela e no núcleo. Estes não. */
const AGENTE_NA_TELA: Record<string, string> = {
  "gestor-onboarding": "onboarding",
  "producao-premium": "producao-social",
  "bibliotecario-distribuidor": "bibliotecario",
};

type Via = "nucleo" | "app";
const filas: Record<Via, { ultima: Promise<number>; proxima: Promise<number> | null }> = {
  nucleo: { ultima: Promise.resolve(0), proxima: null },
  app: { ultima: Promise.resolve(0), proxima: null },
};
function despachar(via: Via): Promise<number> {
  const f = filas[via];
  // Quem chama no meio de uma rodada ganha a próxima, não a que já leu a lista.
  f.proxima ??= f.ultima = f.ultima
    .catch(() => 0)
    .then(() => {
      f.proxima = null;
      return via === "nucleo" ? rodadaNucleo() : rodadaApp();
    });
  return f.proxima;
}
export const despacharNucleo = () => despachar("nucleo");
/** Leva os eventos ao núcleo e, em outra fila, resolve os que são do próprio app. */
export async function despacharEventos(): Promise<number> {
  const [a, b] = await Promise.all([despachar("nucleo"), despachar("app")]);
  return a + b;
}

function pendentes(via: Via, limite: number): Evento[] {
  const tipos = [...locais.keys()];
  return getDb()
    .prepare(
      `SELECT id, tipo, tenant_id, payload_json, tentativas FROM eventos_saida WHERE status = 'pendente' AND proxima_tentativa_em <= ?
       AND tipo ${via === "app" ? "" : "NOT "}IN (${tipos.map(() => "?").join(", ")}) ORDER BY criado_em, rowid LIMIT ?`
    )
    .all(new Date().toISOString(), ...tipos, limite) as unknown as Evento[];
}

/** Quatro conversas por vez: resposta em até 5 minutos mesmo com fila. */
async function rodadaApp(): Promise<number> {
  const db = getDb();
  const lote = pendentes("app", 40);
  const trabalhar = async () => {
    for (let ev = lote.shift(); ev; ev = lote.shift()) {
      try {
        concluir(db, ev.id, await locais.get(ev.tipo)!(ev.tenant_id || "", JSON.parse(ev.payload_json) as Record<string, unknown>));
      } catch (e) {
        falhar(db, ev, e);
      }
    }
  };
  const total = lote.length;
  await Promise.all([trabalhar(), trabalhar(), trabalhar(), trabalhar()]);
  return total;
}

async function rodadaNucleo(): Promise<number> {
  const db = getDb();
  const lote = pendentes("nucleo", 50);
  let feitos = 0;
  let semNucleo = !nucleoConfigurado();
  for (const ev of lote) {
    const payload = JSON.parse(ev.payload_json) as Record<string, unknown>;
    try {
      if (ev.tipo === "aprovacao.decidida" && (!payload.nucleoId || payload.escopo !== "interno")) {
        concluir(db, ev.id, { local: "decisão guardada" });
        continue;
      }
      if (semNucleo) continue;
      const r =
        ev.tipo === "aprovacao.decidida"
          ? await chamar<Resultado>("POST", "/aprovacoes/decidir", {
              aprovacao_id: payload.nucleoId,
              aprovado: payload.status === "aprovado",
              papel: "thomas",
            })
          : await chamar<Resultado>("POST", "/eventos", { eventos: [{ id: ev.id, tipo: ev.tipo, cliente_id: ev.tenant_id || "", payload }] });
      runInTransaction((tx) => {
        for (const p of r.pedidos) guardarPedido(tx, p);
        for (const d of r.decisoes) {
          tx.prepare("UPDATE agents SET execucoes = execucoes + 1, ultima_execucao_em = ?, ultima_prova = ? WHERE id = ?").run(
            new Date().toISOString(), emPortugues(d.decisao), AGENTE_NA_TELA[d.agente] ?? d.agente
          );
        }
        concluir(tx, ev.id, r as unknown as Record<string, unknown>);
      });
      feitos += 1;
    } catch (e) {
      if (e instanceof NucleoFora) {
        // Núcleo fora do ar não gasta tentativa: o evento espera ele voltar.
        semNucleo = true;
        db.prepare("UPDATE eventos_saida SET proxima_tentativa_em = ?, erro = ? WHERE id = ?").run(daqui(60), e.message, ev.id);
        continue;
      }
      falhar(db, ev, e);
    }
  }
  return feitos;
}

function falhar(db: DatabaseSync, ev: Evento, e: unknown): void {
  const tentativas = ev.tentativas + 1;
  const definitivo = (e instanceof NucleoRecusou && e.status < 500) || tentativas >= MAX_TENTATIVAS;
  db.prepare("UPDATE eventos_saida SET status = ?, tentativas = ?, proxima_tentativa_em = ?, erro = ? WHERE id = ?").run(
    definitivo ? "parado" : "pendente", tentativas, daqui(Math.min(3600, 30 * 2 ** tentativas)), (e instanceof Error ? e.message : String(e)).slice(0, 500), ev.id
  );
}

function daqui(segundos: number): string {
  return new Date(Date.now() + segundos * 1000).toISOString();
}

function concluir(db: DatabaseSync, id: string, resultado: Record<string, unknown>): void {
  db.prepare("UPDATE eventos_saida SET status = 'enviado', resultado_json = ?, erro = NULL WHERE id = ?").run(JSON.stringify(resultado), id);
}

export function emPortugues(decisao: string): string {
  const t = decisao.replace(/_/g, " ");
  return t.charAt(0).toUpperCase() + t.slice(1);
}

function guardarPedido(db: DatabaseSync, p: Resultado["pedidos"][number]): void {
  if (db.prepare("SELECT 1 FROM approvals WHERE nucleo_id = ?").get(p.id)) return;
  const cliente = db.prepare("SELECT nome FROM tenants WHERE id = ?").get(p.cliente_id) as { nome: string } | undefined;
  const alvo = TIPO_POR_ACAO[p.acao];
  if (!cliente || !alvo) throw new ErroAprovacao(400, `Pedido do núcleo sem cliente ou ação conhecida: ${p.acao}`);
  const payload = p.evento_json ? ((JSON.parse(p.evento_json) as { payload?: Record<string, unknown> }).payload ?? {}) : {};
  const unico = payload.cobranca === "unico";
  const valor = p.valor_centavos === null ? "" : (p.valor_centavos / 100).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
  pedirAprovacao(db, {
    tenantId: p.cliente_id,
    escopo: "interno",
    tipo: alvo.tipo,
    titulo: alvo.titulo,
    detalhe: `${cliente.nome}. Pedido do agente ${p.agente}.`,
    previewExato: valor ? `${valor}${unico ? ", pagamento único" : p.acao === "fechar_negocio" ? " por mês" : ""}` : emPortugues(p.descricao),
    canal: "Núcleo",
    valorCentavos: p.valor_centavos,
    recurso: `nucleo:${p.id}`,
    recomendacao: "Só segue com o seu sim.",
    nucleoId: p.id,
  });
}

export function estadoParaTela(): EstadoNucleo {
  const db = getDb();
  const n = db.prepare("SELECT COUNT(*) AS n FROM eventos_saida WHERE status = 'pendente'").get() as { n: number };
  const parados = db.prepare("SELECT id, tipo, tenant_id, erro, criado_em FROM eventos_saida WHERE status = 'parado' ORDER BY criado_em DESC LIMIT 20").all() as Array<Record<string, unknown>>;
  const enviados = db.prepare("SELECT resultado_json, tenant_id, criado_em FROM eventos_saida WHERE status = 'enviado' AND resultado_json LIKE '%\"decisoes\":[{%' ORDER BY criado_em DESC LIMIT 30").all() as Array<Record<string, unknown>>;
  return {
    ligado: nucleoConfigurado(),
    pendentes: Number(n.n),
    parados: parados.map((p) => ({ id: String(p.id), tipo: String(p.tipo), tenantId: p.tenant_id ? String(p.tenant_id) : null, erro: String(p.erro || ""), criadoEm: String(p.criado_em) })),
    decisoes: enviados
      .flatMap((e) =>
        (JSON.parse(String(e.resultado_json)) as Resultado).decisoes.map((d) => ({
          agente: d.agente, decisao: emPortugues(d.decisao), motivo: d.motivo, evento: d.tipo, tenantId: e.tenant_id ? String(e.tenant_id) : null, em: String(e.criado_em),
        }))
      )
      .slice(0, 40),
  };
}
