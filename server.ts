import path from "node:path";
import fs from "node:fs";
import crypto from "node:crypto";
import express from "express";
import { z } from "zod";
import { createServer as createViteServer } from "vite";
import {
  ACTIVE_MODEL,
  aiAutocreateScript,
  aiDiagnoseClient,
  aiDraftWhatsappReply,
  aiExtractBrain,
  aiGenerateSiteCopy,
  aiGenerateSocialPack,
  aiGenerateTrafficAds,
  isAiConfigured,
} from "./server/ai.ts";
import {
  claimInitialAdmin,
  getAuthSession,
  loginAdmin,
  requireAuth,
} from "./server/auth.ts";
import { runInSandbox } from "./server/sandbox.ts";
import {
  runAuditorGuardiao,
  runCalculadoraMargem,
  runDedupFila,
  runDiagnosticoSite,
  runValidadorSchemaGeo,
  runVigiaTrafego,
} from "./server/scripts-pool.ts";
import {
  computeAllMargins,
  getStore,
  mutateStore,
  resetSeedStore,
  sanitizeStoreForClient,
} from "./server/store.ts";
import type { BootstrapPayload, ScriptTestCase } from "./shared/types.ts";

const app = express();
const PORT = Number(process.env.PORT || 3000);
const HOST = process.env.HOST || "0.0.0.0";

app.use(express.json({ limit: "256kb" }));
app.use((_req, res, next) => {
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("Cache-Control", "no-store");
  next();
});

function operatorOf(req: express.Request): string {
  return (req as express.Request & { operatorEmail?: string }).operatorEmail || "operador";
}

function makeId(prefix: string): string {
  return `${prefix}-${crypto.randomBytes(4).toString("hex")}`;
}

function buildBootstrap(req: express.Request): BootstrapPayload {
  const store = getStore();
  return {
    auth: getAuthSession(req),
    store: sanitizeStoreForClient(store),
    marginReports: computeAllMargins(store),
    aiConfigured: isAiConfigured(),
    activeModel: ACTIVE_MODEL,
  };
}

// --- Health & Bootstrap ---
app.get("/api/health", (_req, res) => {
  res.json({ ok: true, origem: "EXEMPLO", aiConfigured: isAiConfigured() });
});

app.get("/api/bootstrap", (req, res) => {
  res.json(buildBootstrap(req));
});

// --- Auth ---
app.post("/api/auth/setup", (req, res) => {
  const parsed = z
    .object({
      email: z.string().email().optional().default("thomas@nyroh.local"),
      password: z.string().min(6, "Senha deve ter pelo menos 6 caracteres."),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: parsed.error.issues[0]?.message || "Dados invalidos." });
    return;
  }
  const result = claimInitialAdmin(parsed.data.password, parsed.data.email);
  if (!result.ok) {
    res.status(409).json({ error: result.error });
    return;
  }
  res.status(201).json({ ok: true, token: result.token, email: parsed.data.email });
});

app.post("/api/auth/login", (req, res) => {
  const parsed = z.object({ password: z.string().min(1) }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Informe a senha." });
    return;
  }
  const result = loginAdmin(parsed.data.password);
  if (!result.ok) {
    res.status(401).json({ error: result.error });
    return;
  }
  res.json({ ok: true, token: result.token, email: result.email });
});

// --- Approvals (Falha fechada — append-only decision record) ---
app.post("/api/approvals/:id/decide", requireAuth, (req, res) => {
  const parsed = z
    .object({
      status: z.enum(["aprovado", "recusado"]),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Status deve ser aprovado ou recusado." });
    return;
  }
  const id = String(req.params.id);
  const operator = operatorOf(req);
  const updated = mutateStore((s) => {
    const item = s.approvals.find((a) => a.id === id);
    if (!item) return null;
    item.status = parsed.data.status;
    item.decididoPor = operator;
    item.decididoEm = new Date().toISOString();

    s.variablesHistory.unshift({
      id: makeId("var"),
      tenantId: item.tenantId,
      chave: `aprovacao.${item.tipo}.${item.numero}`,
      camada: "cliente",
      valorAnterior: "pendente",
      valorNovo: parsed.data.status,
      versao: item.numero,
      autor: operator,
      motivo: `${item.titulo} — registrado e relido no servidor`,
      criadoEm: new Date().toISOString(),
    });
    return item;
  });
  if (!updated) {
    res.status(404).json({ error: "Decisao nao encontrada." });
    return;
  }
  res.json({ item: updated, bootstrap: buildBootstrap(req) });
});

// --- Client Brain update (with immutable history) ---
app.put("/api/brains/:tenantId", requireAuth, (req, res) => {
  const tenantId = String(req.params.tenantId);
  const schema = z.object({
    servicos: z.array(z.string().min(1)).max(20).optional(),
    faixaPreco: z.string().max(180).optional(),
    cidadesBairros: z.array(z.string().min(1)).max(30).optional(),
    capacidadeDiaria: z.string().max(180).optional(),
    horarios: z.string().max(180).optional(),
    garantia: z.string().max(260).optional(),
    formaPagamento: z.string().max(200).optional(),
    tomDeVoz: z.string().max(320).optional(),
    podeResponderSozinho: z.array(z.string().min(1)).max(20).optional(),
    exigeAprovacao: z.array(z.string().min(1)).max(20).optional(),
    nuncaPrometer: z.array(z.string().min(1)).max(20).optional(),
    responsavelLeadQuente: z.string().max(120).optional(),
    motivo: z.string().max(200).optional(),
  });
  const parsed = schema.safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Campos invalidos para o Cerebro do Cliente." });
    return;
  }
  const operator = operatorOf(req);
  const updated = mutateStore((s) => {
    const brain = s.clientBrains.find((b) => b.tenantId === tenantId);
    if (!brain) return null;
    const prevVersion = brain.versao;
    const { motivo, ...fields } = parsed.data;
    Object.assign(brain, fields);
    brain.versao += 1;
    brain.atualizadoEm = new Date().toISOString();
    s.variablesHistory.unshift({
      id: makeId("var"),
      tenantId,
      chave: "cerebro.cliente",
      camada: "cliente",
      valorAnterior: `v${prevVersion}`,
      valorNovo: `v${brain.versao}`,
      versao: brain.versao,
      autor: operator,
      motivo: motivo || "Atualizacao manual do Cerebro do Cliente",
      criadoEm: brain.atualizadoEm,
    });
    return brain;
  });
  if (!updated) {
    res.status(404).json({ error: "Cliente nao encontrado." });
    return;
  }
  res.json({ brain: updated, bootstrap: buildBootstrap(req) });
});

// --- Update tenant human hours (live margin recalculation) ---
app.patch("/api/tenants/:tenantId/hours", requireAuth, (req, res) => {
  const tenantId = String(req.params.tenantId);
  const parsed = z
    .object({
      horasHumanasMes: z.number().min(0).max(200),
      custoHoraHumanaBrl: z.number().min(10).max(500).optional(),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Horas invalidas." });
    return;
  }
  const operator = operatorOf(req);
  const ok = mutateStore((s) => {
    const t = s.tenants.find((x) => x.id === tenantId);
    if (!t) return false;
    const prev = `${t.horasHumanasMes}h`;
    t.horasHumanasMes = parsed.data.horasHumanasMes;
    if (parsed.data.custoHoraHumanaBrl !== undefined) {
      t.custoHoraHumanaBrl = parsed.data.custoHoraHumanaBrl;
    }
    s.variablesHistory.unshift({
      id: makeId("var"),
      tenantId,
      chave: "financeiro.horas_humanas_mes",
      camada: "cliente",
      valorAnterior: prev,
      valorNovo: `${t.horasHumanasMes}h`,
      versao: Date.now(),
      autor: operator,
      motivo: "Ajuste de horas humanas para calculo real de margem",
      criadoEm: new Date().toISOString(),
    });
    return true;
  });
  if (!ok) {
    res.status(404).json({ error: "Cliente nao encontrado." });
    return;
  }
  res.json({ bootstrap: buildBootstrap(req) });
});

// --- Onboarding access status toggle ---
app.patch("/api/brains/:tenantId/access", requireAuth, (req, res) => {
  const tenantId = String(req.params.tenantId);
  const parsed = z
    .object({
      canal: z.string().min(1),
      status: z.enum(["conectado", "pendente", "sem_acesso"]),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Parametros invalidos." });
    return;
  }
  mutateStore((s) => {
    const brain = s.clientBrains.find((b) => b.tenantId === tenantId);
    if (!brain) return;
    const access = brain.acessosOficiais.find((a) => a.canal === parsed.data.canal);
    if (access) access.status = parsed.data.status;
  });
  res.json({ bootstrap: buildBootstrap(req) });
});

// --- Queue jobs ---
app.post("/api/queue/:jobId/resolve", requireAuth, (req, res) => {
  const jobId = String(req.params.jobId);
  mutateStore((s) => {
    const job = s.queueJobs.find((j) => j.id === jobId);
    if (!job) return;
    job.status = "done";
    job.fogo = false;
    job.prazo = "Concluído";
    job.atualizadoEm = new Date().toISOString();
  });
  res.json({ bootstrap: buildBootstrap(req) });
});

// --- Leads & WhatsApp thread ---
app.post("/api/leads/:leadId/assume", requireAuth, (req, res) => {
  const leadId = String(req.params.leadId);
  mutateStore((s) => {
    const lead = s.leads.find((l) => l.id === leadId);
    if (!lead) return;
    lead.assumidoPorHumano = true;
  });
  res.json({ bootstrap: buildBootstrap(req) });
});

app.post("/api/leads/:leadId/message", requireAuth, (req, res) => {
  const leadId = String(req.params.leadId);
  const parsed = z
    .object({
      texto: z.string().min(1).max(2000),
      autor: z.enum(["agente", "humano"]).optional().default("humano"),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Mensagem invalida." });
    return;
  }
  const now = new Date();
  const hora = now.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
  const result = mutateStore((s) => {
    const lead = s.leads.find((l) => l.id === leadId);
    if (!lead) return null;
    const windowCheck = runDedupFila({
      dedupKey: `${lead.id}:${parsed.data.texto.slice(0, 24)}`,
      chavesExistentes: [],
      ultimaMsgClienteIso: lead.ultimaMsgClienteEm,
    });
    lead.mensagens.push({
      id: makeId("msg"),
      autor: parsed.data.autor,
      texto: parsed.data.texto,
      hora,
    });
    if (parsed.data.autor === "humano") lead.assumidoPorHumano = true;
    return { lead, windowCheck };
  });
  if (!result) {
    res.status(404).json({ error: "Lead nao encontrado." });
    return;
  }
  res.json({ ...result, bootstrap: buildBootstrap(req) });
});

// --- Content assets approve batch ---
app.post("/api/assets/approve-batch", requireAuth, (req, res) => {
  const parsed = z
    .object({
      tenantId: z.string().min(1),
      frente: z.enum(["site_seo_geo", "social", "reputacao"]).optional(),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Parametros invalidos." });
    return;
  }
  const count = mutateStore((s) => {
    let n = 0;
    for (const a of s.contentAssets) {
      if (a.tenantId === parsed.data.tenantId && a.status === "rascunho") {
        if (!parsed.data.frente || a.frente === parsed.data.frente) {
          a.status = "aprovado";
          n += 1;
        }
      }
    }
    return n;
  });
  res.json({ approved: count, bootstrap: buildBootstrap(req) });
});

// --- Send review request (creates queue item) ---
app.post("/api/reputacao/request-review", requireAuth, (req, res) => {
  const parsed = z
    .object({
      tenantId: z.string().min(1),
      clienteNome: z.string().min(1).max(120),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Informe o nome do cliente." });
    return;
  }
  mutateStore((s) => {
    const t = s.tenants.find((x) => x.id === parsed.data.tenantId);
    if (!t) return;
    const dedupKey = `${t.id}:review:${parsed.data.clienteNome.toLowerCase().trim()}`;
    const exists = s.queueJobs.some((j) => j.dedupKey === dedupKey);
    if (!exists) {
      s.queueJobs.unshift({
        id: makeId("job"),
        tenantId: t.id,
        dedupKey,
        tipo: "reputacao",
        titulo: `Pedido de avaliação Google para ${parsed.data.clienteNome} (sem review gating)`,
        dono: "Script",
        prazo: "Hoje",
        fogo: false,
        tentativas: 1,
        maxTentativas: 3,
        status: "pending",
        criadoEm: new Date().toISOString(),
        atualizadoEm: new Date().toISOString(),
      });
    }
    s.contentAssets.unshift({
      id: makeId("asset"),
      tenantId: t.id,
      frente: "reputacao",
      tipo: "pedido_avaliacao",
      titulo: `Pedido de avaliação · ${parsed.data.clienteNome}`,
      resumo: "Mensagem direta e honesta (sem filtrar apenas notas altas).",
      conteudo: `Oi ${parsed.data.clienteNome}! Obrigado por escolher a ${t.nome}. Se puder deixar sua avaliação sincera no Google (nota e comentário real), ajuda muito quem está procurando nosso serviço em ${t.cidade}.`,
      status: "rascunho",
      qaResultado: { aprovado: true, avisos: [] },
      criadoEm: new Date().toISOString(),
    });
  });
  res.json({ bootstrap: buildBootstrap(req) });
});

// --- Execute zero-token scripts live ---
app.post("/api/scripts/run/:scriptId", requireAuth, async (req, res) => {
  const scriptId = String(req.params.scriptId);
  const tenantId = typeof req.body?.tenantId === "string" ? req.body.tenantId : "lara-estudio";
  const store = getStore();
  const tenant = store.tenants.find((t) => t.id === tenantId) || store.tenants[0];
  const brain = store.clientBrains.find((b) => b.tenantId === tenant.id) || store.clientBrains[0];

  let output: Record<string, unknown>;
  try {
    if (scriptId === "diagnostico-site") {
      const targetUrl = typeof req.body?.url === "string" && req.body.url.trim() ? req.body.url : tenant.siteUrl;
      output = await runDiagnosticoSite(targetUrl);
    } else if (scriptId === "vigia-trafego") {
      const camps = tenantId === "todos" ? store.campaigns : store.campaigns.filter((c) => c.tenantId === tenant.id);
      output = runVigiaTrafego(camps);
    } else if (scriptId === "calculadora-margem") {
      const entries = store.costLedger.filter((e) => e.tenantId === tenant.id);
      const llm = entries.filter((e) => e.tipo === "llm").reduce((acc, e) => acc + e.custoBrl, 0);
      const scr = entries.filter((e) => e.tipo === "script").reduce((acc, e) => acc + e.custoBrl, 0);
      output = runCalculadoraMargem(tenant, llm, scr) as unknown as Record<string, unknown>;
    } else if (scriptId === "validador-schema-geo") {
      output = runValidadorSchemaGeo(tenant, brain);
    } else if (scriptId === "dedup-fila") {
      const lead = store.leads.find((l) => l.tenantId === tenant.id);
      output = runDedupFila({
        dedupKey: `${tenant.id}:check:${new Date().toISOString().slice(0, 13)}`,
        chavesExistentes: store.queueJobs.map((j) => j.dedupKey),
        ultimaMsgClienteIso: lead?.ultimaMsgClienteEm,
      });
    } else if (scriptId === "auditor-qualidade-guardiao") {
      const texto =
        typeof req.body?.texto === "string" && req.body.texto.trim()
          ? req.body.texto
          : store.contentAssets.find((a) => a.tenantId === tenant.id)?.conteudo || "Agende no WhatsApp.";
      output = runAuditorGuardiao(texto, brain);
    } else {
      const custom = store.scriptsLibrary.find((sc) => sc.id === scriptId && sc.origem === "autocriado");
      if (!custom) {
        res.status(404).json({ error: "Script nao encontrado." });
        return;
      }
      const sampleInput = (req.body?.entrada as Record<string, unknown>) || custom.testes[0]?.entrada || { valor: "teste" };
      const sandboxRes = runInSandbox(custom.codigo, [{ nome: "execucao", entrada: sampleInput, esperadoOk: true }]);
      output = { ok: sandboxRes.results[0]?.ok ?? false, sandbox: sandboxRes };
    }

    mutateStore((s) => {
      const sc = s.scriptsLibrary.find((x) => x.id === scriptId);
      if (sc) {
        sc.execucoes += 1;
        sc.ultimaExecucaoEm = new Date().toISOString();
        sc.ultimoResultado = output.ok ? "ok · executado" : "alerta / reprovado";
      }
      s.costLedger.unshift({
        id: makeId("cost"),
        tenantId: tenant.id,
        tipo: "script",
        acao: `script:${scriptId}`,
        custoBrl: sc?.custoPorExecucaoBrl ?? 0.0001,
        tokens: 0,
        horas: 0,
        criadoEm: new Date().toISOString(),
      });
    });

    res.json({ output, bootstrap: buildBootstrap(req) });
  } catch (err) {
    res.status(500).json({ error: err instanceof Error ? err.message : "Erro ao rodar script." });
  }
});

// --- Sandbox test + promote + rollback for autocreated scripts ---
app.post("/api/scripts/sandbox-promote", requireAuth, (req, res) => {
  const parsed = z
    .object({
      nome: z.string().min(2).max(60),
      frente: z.string().min(2).max(60),
      descricao: z.string().min(5).max(300),
      codigo: z.string().min(10).max(6000),
      testes: z
        .array(
          z.object({
            nome: z.string().min(1),
            entrada: z.record(z.string(), z.unknown()),
            esperadoOk: z.boolean(),
            esperadoCampo: z.string().optional(),
            esperadoValor: z.unknown().optional(),
          })
        )
        .min(1),
    })
    .safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Payload de script invalido." });
    return;
  }

  const sandboxResult = runInSandbox(parsed.data.codigo, parsed.data.testes as ScriptTestCase[]);
  if (!sandboxResult.passed) {
    res.status(422).json({ error: sandboxResult.summary, sandbox: sandboxResult });
    return;
  }

  const id = parsed.data.nome
    .toLowerCase()
    .replace(/[^a-z0-9-]+/g, "-")
    .replace(/^-|-$/g, "");

  const scriptItem = mutateStore((s) => {
    const existing = s.scriptsLibrary.find((x) => x.id === id);
    if (existing) {
      existing.versoesAnteriores.unshift({
        versao: existing.versao,
        codigo: existing.codigo,
        promovidoEm: existing.ultimaExecucaoEm || new Date().toISOString(),
        nota: `Backup antes da v${existing.versao + 1}`,
      });
      existing.versao += 1;
      existing.codigo = parsed.data.codigo;
      existing.descricao = parsed.data.descricao;
      existing.testes = parsed.data.testes as ScriptTestCase[];
      existing.status = "promovido";
      existing.ultimoResultado = sandboxResult.summary;
      return existing;
    }
    const created = {
      id: id || makeId("scr"),
      nome: parsed.data.nome,
      frente: parsed.data.frente,
      descricao: parsed.data.descricao,
      versao: 1,
      versoesAnteriores: [],
      codigo: parsed.data.codigo,
      execucoes: 0,
      economiaPorExecucaoBrl: 0.03,
      custoPorExecucaoBrl: 0.0001,
      origem: "autocriado" as const,
      status: "promovido" as const,
      ultimaExecucaoEm: new Date().toISOString(),
      ultimoResultado: sandboxResult.summary,
      testes: parsed.data.testes as ScriptTestCase[],
    };
    s.scriptsLibrary.unshift(created);
    return created;
  });

  res.status(201).json({ script: scriptItem, sandbox: sandboxResult, bootstrap: buildBootstrap(req) });
});

app.post("/api/scripts/:scriptId/rollback", requireAuth, (req, res) => {
  const scriptId = String(req.params.scriptId);
  const result = mutateStore((s) => {
    const sc = s.scriptsLibrary.find((x) => x.id === scriptId);
    if (!sc || !sc.versoesAnteriores.length) return null;
    const prev = sc.versoesAnteriores.shift()!;
    sc.codigo = prev.codigo;
    sc.versao = prev.versao;
    sc.ultimoResultado = `Rollback concluido para v${prev.versao}`;
    return sc;
  });
  if (!result) {
    res.status(400).json({ error: "Nenhuma versao anterior disponivel para rollback." });
    return;
  }
  res.json({ script: result, bootstrap: buildBootstrap(req) });
});

// --- Real AI Endpoints (server-side @google/genai Interactions API) ---
app.post("/api/ai/diagnostico", requireAuth, async (req, res) => {
  const parsed = z.object({ tenantId: z.string(), url: z.string().min(4) }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Informe tenantId e URL validos." });
    return;
  }
  const store = getStore();
  const tenant = store.tenants.find((t) => t.id === parsed.data.tenantId);
  const brain = store.clientBrains.find((b) => b.tenantId === parsed.data.tenantId);
  if (!tenant || !brain) {
    res.status(404).json({ error: "Cliente nao encontrado." });
    return;
  }
  try {
    const siteChecks = await runDiagnosticoSite(parsed.data.url);
    const aiRes = await aiDiagnoseClient(tenant, brain, siteChecks);
    mutateStore((s) => {
      s.diagnoses.unshift({
        id: makeId("diag"),
        tenantId: tenant.id,
        url: parsed.data.url,
        criadoEm: new Date().toISOString(),
        checks: siteChecks,
        analiseIa: aiRes.data.resumoExecutivo,
        roadmap: aiRes.data.roadmap,
        origem: "REAL_HTTP",
      });
      s.costLedger.unshift({
        id: makeId("cost"),
        tenantId: tenant.id,
        tipo: "llm",
        acao: "Diagnostico IA + Plano Mestre",
        custoBrl: aiRes.estimatedCostBrl,
        tokens: aiRes.estimatedTokens,
        horas: 0,
        criadoEm: new Date().toISOString(),
      });
    });
    res.json({ siteChecks, ai: aiRes.data, bootstrap: buildBootstrap(req) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/ai/onboarding-brain", requireAuth, async (req, res) => {
  const parsed = z.object({ tenantId: z.string(), notes: z.string().min(10).max(6000) }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Envie notas do cliente (minimo 10 caracteres)." });
    return;
  }
  const store = getStore();
  const tenant = store.tenants.find((t) => t.id === parsed.data.tenantId);
  if (!tenant) {
    res.status(404).json({ error: "Cliente nao encontrado." });
    return;
  }
  try {
    const aiRes = await aiExtractBrain(parsed.data.notes, tenant);
    mutateStore((s) => {
      const brain = s.clientBrains.find((b) => b.tenantId === tenant.id);
      if (brain) {
        if (aiRes.data.servicos?.length) brain.servicos = aiRes.data.servicos;
        if (aiRes.data.faixaPreco) brain.faixaPreco = aiRes.data.faixaPreco;
        if (aiRes.data.cidadesBairros?.length) brain.cidadesBairros = aiRes.data.cidadesBairros;
        if (aiRes.data.capacidadeDiaria) brain.capacidadeDiaria = aiRes.data.capacidadeDiaria;
        if (aiRes.data.horarios) brain.horarios = aiRes.data.horarios;
        if (aiRes.data.garantia) brain.garantia = aiRes.data.garantia;
        if (aiRes.data.tomDeVoz) brain.tomDeVoz = aiRes.data.tomDeVoz;
        if (aiRes.data.nuncaPrometer?.length) brain.nuncaPrometer = aiRes.data.nuncaPrometer;
        if (aiRes.data.objecoesRespostas?.length) brain.objecoesRespostas = aiRes.data.objecoesRespostas;
        brain.versao += 1;
        brain.atualizadoEm = new Date().toISOString();
      }
      s.costLedger.unshift({
        id: makeId("cost"),
        tenantId: tenant.id,
        tipo: "llm",
        acao: "Onboarding -> Cerebro estruturado",
        custoBrl: aiRes.estimatedCostBrl,
        tokens: aiRes.estimatedTokens,
        horas: 0,
        criadoEm: new Date().toISOString(),
      });
    });
    res.json({ extracted: aiRes.data, bootstrap: buildBootstrap(req) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/ai/site-seo-geo", requireAuth, async (req, res) => {
  const parsed = z.object({ tenantId: z.string() }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "tenantId invalido." });
    return;
  }
  const store = getStore();
  const tenant = store.tenants.find((t) => t.id === parsed.data.tenantId);
  const brain = store.clientBrains.find((b) => b.tenantId === parsed.data.tenantId);
  if (!tenant || !brain) {
    res.status(404).json({ error: "Cliente nao encontrado." });
    return;
  }
  try {
    const aiRes = await aiGenerateSiteCopy(tenant, brain);
    const qa = runAuditorGuardiao(aiRes.data.conteudo, brain);
    mutateStore((s) => {
      s.contentAssets.unshift({
        id: makeId("asset"),
        tenantId: tenant.id,
        frente: "site_seo_geo",
        tipo: "landing",
        titulo: aiRes.data.titulo,
        resumo: aiRes.data.resumo,
        conteudo: aiRes.data.conteudo,
        status: "rascunho",
        qaResultado: { aprovado: Boolean(qa.aprovado), avisos: (qa.avisos as string[]) || [] },
        criadoEm: new Date().toISOString(),
      });
      s.costLedger.unshift({
        id: makeId("cost"),
        tenantId: tenant.id,
        tipo: "llm",
        acao: "Copy Landing + SEO/GEO",
        custoBrl: aiRes.estimatedCostBrl,
        tokens: aiRes.estimatedTokens,
        horas: 0,
        criadoEm: new Date().toISOString(),
      });
    });
    res.json({ data: aiRes.data, qa, bootstrap: buildBootstrap(req) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/ai/social-pack", requireAuth, async (req, res) => {
  const parsed = z.object({ tenantId: z.string() }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "tenantId invalido." });
    return;
  }
  const store = getStore();
  const tenant = store.tenants.find((t) => t.id === parsed.data.tenantId);
  const brain = store.clientBrains.find((b) => b.tenantId === parsed.data.tenantId);
  if (!tenant || !brain) {
    res.status(404).json({ error: "Cliente nao encontrado." });
    return;
  }
  try {
    const aiRes = await aiGenerateSocialPack(tenant, brain);
    mutateStore((s) => {
      for (const peca of aiRes.data.pecas) {
        const qa = runAuditorGuardiao(peca.conteudo, brain);
        s.contentAssets.unshift({
          id: makeId("asset"),
          tenantId: tenant.id,
          frente: "social",
          tipo: peca.tipo,
          titulo: peca.titulo,
          resumo: peca.resumo,
          conteudo: peca.conteudo,
          status: "rascunho",
          qaResultado: { aprovado: Boolean(qa.aprovado), avisos: (qa.avisos as string[]) || [] },
          criadoEm: new Date().toISOString(),
        });
      }
      s.costLedger.unshift({
        id: makeId("cost"),
        tenantId: tenant.id,
        tipo: "llm",
        acao: "Lote social (3 pecas)",
        custoBrl: aiRes.estimatedCostBrl,
        tokens: aiRes.estimatedTokens,
        horas: 0,
        criadoEm: new Date().toISOString(),
      });
    });
    res.json({ data: aiRes.data, bootstrap: buildBootstrap(req) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/ai/traffic-ads", requireAuth, async (req, res) => {
  const parsed = z.object({ tenantId: z.string() }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "tenantId invalido." });
    return;
  }
  const store = getStore();
  const tenant = store.tenants.find((t) => t.id === parsed.data.tenantId);
  const brain = store.clientBrains.find((b) => b.tenantId === parsed.data.tenantId);
  if (!tenant || !brain) {
    res.status(404).json({ error: "Cliente nao encontrado." });
    return;
  }
  try {
    const aiRes = await aiGenerateTrafficAds(tenant, brain);
    mutateStore((s) => {
      s.campaigns.unshift({
        id: makeId("camp"),
        tenantId: tenant.id,
        canal: aiRes.data.canal,
        nome: aiRes.data.nomeCampanha,
        status: "rascunho_pausado",
        orcamentoDiarioBrl: Math.max(10, Math.min(500, Math.round(aiRes.data.orcamentoDiarioSugeridoBrl))),
        gastoTotalBrl: 0,
        receitaBrl: 0,
        conversasQualificadas: 0,
        vendas: 0,
        cpcBrl: 0,
        frequencia: 0,
        pixelOk: brain.acessosOficiais.some((a) => a.canal.includes("Meta") && a.status === "conectado"),
        criativoPrincipal: aiRes.data.conceitoPrincipal,
        diagnostico: `Rascunho pausado (falha fechada): ${aiRes.data.justificativa}`,
        origem: "EXEMPLO",
      });
      const nextNum = (s.approvals.reduce((m, a) => Math.max(m, a.numero), 0) || 0) + 1;
      s.approvals.unshift({
        id: makeId("dec"),
        numero: nextNum,
        tenantId: tenant.id,
        tipo: "gastar",
        titulo: `Ativar campanha "${aiRes.data.nomeCampanha}"?`,
        detalhe: `${aiRes.data.canal} · R$ ${Math.round(aiRes.data.orcamentoDiarioSugeridoBrl)}/dia. Copy: ${aiRes.data.copyAnuncio.slice(0, 160)}`,
        canal: aiRes.data.canal,
        valorBrl: Math.round(aiRes.data.orcamentoDiarioSugeridoBrl),
        recomendacao: aiRes.data.justificativa,
        status: "pendente",
        decididoPor: null,
        decididoEm: null,
        criadoEm: new Date().toISOString(),
        origem: "EXEMPLO",
      });
      s.costLedger.unshift({
        id: makeId("cost"),
        tenantId: tenant.id,
        tipo: "llm",
        acao: "Criacao campanha pausada IA",
        custoBrl: aiRes.estimatedCostBrl,
        tokens: aiRes.estimatedTokens,
        horas: 0,
        criadoEm: new Date().toISOString(),
      });
    });
    res.json({ data: aiRes.data, bootstrap: buildBootstrap(req) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/ai/whatsapp-reply", requireAuth, async (req, res) => {
  const parsed = z.object({ leadId: z.string() }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "leadId invalido." });
    return;
  }
  const store = getStore();
  const lead = store.leads.find((l) => l.id === parsed.data.leadId);
  if (!lead) {
    res.status(404).json({ error: "Lead nao encontrado." });
    return;
  }
  const tenant = store.tenants.find((t) => t.id === lead.tenantId)!;
  const brain = store.clientBrains.find((b) => b.tenantId === lead.tenantId)!;
  try {
    const aiRes = await aiDraftWhatsappReply(tenant, brain, lead.mensagens);
    const qa = runAuditorGuardiao(aiRes.data.resposta, brain);
    mutateStore((s) => {
      s.costLedger.unshift({
        id: makeId("cost"),
        tenantId: tenant.id,
        tipo: "llm",
        acao: "Rascunho resposta WhatsApp",
        custoBrl: aiRes.estimatedCostBrl,
        tokens: aiRes.estimatedTokens,
        horas: 0,
        criadoEm: new Date().toISOString(),
      });
    });
    res.json({ draft: aiRes.data, qa, bootstrap: buildBootstrap(req) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/ai/autocriar-script", requireAuth, async (req, res) => {
  const parsed = z.object({ problema: z.string().min(8).max(1000) }).safeParse(req.body);
  if (!parsed.success) {
    res.status(400).json({ error: "Descreva a tarefa repetida (minimo 8 caracteres)." });
    return;
  }
  try {
    const aiRes = await aiAutocreateScript(parsed.data.problema);
    const sandbox = runInSandbox(aiRes.data.codigo, aiRes.data.testes);
    mutateStore((s) => {
      s.costLedger.unshift({
        id: makeId("cost"),
        tenantId: s.tenants[0]?.id || "alpha-peliculas",
        tipo: "llm",
        acao: "Arquiteto -> gerou script candidato",
        custoBrl: aiRes.estimatedCostBrl,
        tokens: aiRes.estimatedTokens,
        horas: 0,
        criadoEm: new Date().toISOString(),
      });
    });
    res.json({ candidate: aiRes.data, sandbox, bootstrap: buildBootstrap(req) });
  } catch (err) {
    res.status(502).json({ error: err instanceof Error ? err.message : "Erro ao chamar Gemini API." });
  }
});

app.post("/api/admin/reset-demo", requireAuth, (_req, res) => {
  resetSeedStore();
  res.json({ ok: true });
});

// --- Frontend Serving (Vite dev middleware or built dist/) ---
async function start(): Promise<void> {
  const distDir = path.resolve(process.cwd(), "dist");
  const isProd = process.env.NODE_ENV === "production" && fs.existsSync(distDir);

  if (isProd) {
    app.use(express.static(distDir));
    app.get("/{*splat}", (_req, res) => {
      res.sendFile(path.join(distDir, "index.html"));
    });
  } else {
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: "spa",
    });
    app.use(vite.middlewares);
  }

  app.listen(PORT, HOST, () => {
    console.log(`Nyroh OS rodando em http://${HOST}:${PORT}`);
  });
}

start().catch((err) => {
  console.error("Falha ao iniciar servidor:", err);
  process.exit(1);
});
