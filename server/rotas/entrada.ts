import type { Express, Request } from "express";
import { z } from "zod";
import { requireAuth, requirePermission, type AuthedRequest } from "../auth.ts";
import { buildBootstrapForUser } from "../bootstrap.ts";
import { iguais } from "../config.ts";
import { getDb, listTenants, logAudit } from "../db.ts";
import { despacharEventos } from "../nucleo.ts";
import { rateLimit } from "../security.ts";
import { assinaturaValida, guardarEventos, processarEvento, separarEventos, type Provider } from "../webhooks.ts";

const PROVIDERS = new Set(["whatsapp", "billing"]);

export function rotasEntrada(app: Express): void {
  const limite = rateLimit({ keyPrefix: "webhook", max: 600, windowMs: 60_000 });

  // Conferência que a Meta faz ao cadastrar o endereço
  app.get("/api/webhooks/whatsapp", limite, (req, res) => {
    const esperado = process.env.WHATSAPP_VERIFY_TOKEN?.trim();
    if (!esperado || req.query["hub.mode"] !== "subscribe" || !iguais(String(req.query["hub.verify_token"] ?? ""), esperado)) {
      return void res.sendStatus(403);
    }
    res.type("text/plain").send(String(req.query["hub.challenge"] ?? ""));
  });

  app.post("/api/webhooks/:provider", limite, (req, res) => {
    const provider = String(req.params.provider);
    if (!PROVIDERS.has(provider)) return void res.status(404).json({ error: "Origem desconhecida." });
    const corpo = (req as Request & { corpoBruto?: Buffer }).corpoBruto ?? Buffer.alloc(0);
    const a = assinaturaValida(provider as Provider, req.headers, corpo);
    if (a.semSegredo) return void res.status(503).json({ error: "Entrada fechada: falta configurar o segredo desta origem." });
    if (!a.ok || !a.formato) return void res.status(401).json({ error: "Assinatura inválida." });
    const eventos = separarEventos(a.formato, provider as Provider, (req.body ?? {}) as Record<string, unknown>);
    if (eventos.some((e) => !/^[\w:.=+/-]{3,300}$/.test(e.externalId))) return void res.status(400).json({ error: "Evento sem identificação." });
    const { ids, repetidos } = guardarEventos(provider as Provider, eventos, corpo);
    // Já está guardado: a partir daqui a resposta é 200, e falha vira nova tentativa nossa.
    const resultados = ids.map(processarEvento);
    void despacharEventos().catch((e) => console.error("Envio de eventos falhou:", e));
    res.json({ ok: true, recebidos: ids.length, repetidos, paraTentarDeNovo: resultados.filter((r) => r === "retry").length });
  });

  app.post("/api/webhook-events/:id/reprocessar", requireAuth, requirePermission("queue:write"), (req, res) => {
    const user = (req as AuthedRequest).authUser;
    const id = String(req.params.id);
    const ev = getDb().prepare("SELECT status, corpo_json FROM webhook_events WHERE id = ?").get(id) as { status: string; corpo_json: string | null } | undefined;
    if (!ev) return void res.status(404).json({ error: "Evento não encontrado." });
    if (ev.status === "processado") return void res.status(409).json({ error: "Este evento já foi processado." });
    if (!ev.corpo_json) return void res.status(409).json({ error: "Este evento é antigo e não guardou o conteúdo original." });
    const resultado = processarEvento(id);
    logAudit({
      tenantId: null, autorId: user.id, autorNome: user.nome, autorRole: user.role,
      acao: "webhook_reprocessado", entidade: "webhook_event", entidadeId: id, depois: { resultado }, motivo: "Nova tentativa pedida no cockpit",
    });
    res.json({ ok: resultado === "processado", resultado, bootstrap: buildBootstrapForUser(req, user) });
  });

  // Liga o número de WhatsApp (phone_number_id) ou a conta de anúncio ao cliente dono
  app.post("/api/canais", requireAuth, (req, res) => {
    const user = (req as AuthedRequest).authUser;
    if (user.role !== "thomas") return void res.status(403).json({ error: "Só o Thomas liga uma conta a um cliente." });
    const p = z.object({ provider: z.enum(["whatsapp", "meta_ads", "google_ads"]), contaExterna: z.string().regex(/^\d{5,25}$/), tenantId: z.string().min(1).max(80) }).safeParse(req.body);
    if (!p.success || !listTenants(p.data.tenantId)[0]) return void res.status(400).json({ error: "Informe o ID da conta (só dígitos) e um cliente existente." });
    try {
      getDb().prepare("INSERT INTO canais_tenant (provider, conta_externa, tenant_id, criado_em) VALUES (?, ?, ?, ?)").run(p.data.provider, p.data.contaExterna, p.data.tenantId, new Date().toISOString());
    } catch {
      return void res.status(409).json({ error: "Esta conta já está ligada a um cliente." });
    }
    logAudit({
      tenantId: p.data.tenantId, autorId: user.id, autorNome: user.nome, autorRole: user.role,
      acao: "canal_ligado", entidade: "canal", entidadeId: p.data.contaExterna, depois: p.data, motivo: "Conta ligada ao cliente",
    });
    res.status(201).json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
  });
}
