import type { Express } from "express";
import { z } from "zod";
import { canAccessTenant, requireAuth, requirePermission, type AuthedRequest } from "../auth.ts";
import { buildBootstrapForUser } from "../bootstrap.ts";
import { fecharSugestao, iaDoCliente, prepararResposta } from "../cerebro.ts";
import { getDb, listLeads, listTenants, logAudit } from "../db.ts";
import { buscarLead, executarFerramenta, Proposta } from "../ia/ferramentas.ts";
import { ErroIa, estadoIa } from "../ia/provedores.ts";
import { novoId } from "../config.ts";
import { rateLimit } from "../security.ts";

export function rotasIa(app: Express): void {
  const limite = rateLimit({ keyPrefix: "ia-conversa", max: 30, windowMs: 60_000 });

  app.post("/api/leads/:id/sugestao", limite, requireAuth, requirePermission("leads:write"), async (req, res) => {
    const user = (req as AuthedRequest).authUser;
    const lead = buscarLead(String(req.params.id));
    if (!lead) return void res.status(404).json({ error: "Contato não encontrado." });
    if (!canAccessTenant(user, lead.tenantId)) return void res.status(403).json({ error: "Acesso negado a conversa de outra empresa." });
    const e = estadoIa();
    if (!e.configurada) return void res.status(503).json({ error: e.falta });
    try {
      const sugestao = await prepararResposta(lead.id, "botao");
      res.json({ sugestao, bootstrap: buildBootstrapForUser(req, user) });
    } catch (err) {
      if (!(err instanceof ErroIa)) throw err;
      res.status(409).json({ error: err.message });
    }
  });

  app.post("/api/leads/:id/sugestao/:decisao/descartar", requireAuth, requirePermission("leads:write"), (req, res) => {
    const user = (req as AuthedRequest).authUser;
    const lead = buscarLead(String(req.params.id));
    if (!lead || !canAccessTenant(user, lead.tenantId)) return void res.status(404).json({ error: "Contato não encontrado." });
    fecharSugestao(String(req.params.decisao), lead.id, null, user);
    res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
  });

  // Limite de gasto e autonomia: decisão de dinheiro e de envio, só do Thomas.
  app.patch("/api/tenants/:id/ia", requireAuth, (req, res) => {
    const user = (req as AuthedRequest).authUser;
    if (user.role !== "thomas") return void res.status(403).json({ error: "Só o Thomas muda o limite e a autonomia da IA." });
    const tenantId = String(req.params.id);
    const p = z.object({ limiteBrl: z.number().min(0).max(5000).optional(), autonomia: z.enum(["sugerir", "sozinha"]).optional() }).safeParse(req.body);
    if (!p.success || !listTenants(tenantId)[0]) return void res.status(400).json({ error: "Informe um limite entre 0 e 5000 reais, ou a autonomia." });
    const antes = iaDoCliente(tenantId);
    if (p.data.autonomia === "sozinha" && !antes.liberada) return void res.status(409).json({ error: `Ainda não dá para liberar. Falta: ${antes.faltam.join("; ")}.` });
    getDb()
      .prepare("UPDATE tenants SET ia_limite_brl_mes = COALESCE(?, ia_limite_brl_mes), ia_autonomia = COALESCE(?, ia_autonomia) WHERE id = ?")
      .run(p.data.limiteBrl ?? null, p.data.autonomia ?? null, tenantId);
    logAudit({
      tenantId, autorId: user.id, autorNome: user.nome, autorRole: user.role, acao: "ia_ajustada", entidade: "tenant", entidadeId: tenantId,
      antes: { limiteBrl: antes.limiteBrl, autonomia: antes.autonomia }, depois: p.data, motivo: "Limite ou autonomia da IA alterados",
    });
    res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
  });

  // O sistema mostra o que se repete. Quem escreve a regra e manda usar é o Thomas.
  app.post("/api/regras-nicho/:id/decidir", requireAuth, (req, res) => {
    const user = (req as AuthedRequest).authUser;
    if (user.role !== "thomas") return void res.status(403).json({ error: "Só o Thomas aprova regra de nicho." });
    const p = z.discriminatedUnion("estado", [z.object({ estado: z.literal("aprovada"), regra: z.string().trim().min(10).max(300) }), z.object({ estado: z.literal("recusada") })]).safeParse(req.body);
    if (!p.success) return void res.status(400).json({ error: "Escreva a regra em uma frase, de 10 a 300 letras." });
    const id = String(req.params.id);
    const regra = p.data.estado === "aprovada" ? p.data.regra : null;
    const r = getDb().prepare("UPDATE regras_nicho SET estado = ?, regra = ?, decidido_por = ? WHERE id = ? AND estado = 'pendente'").run(p.data.estado, regra, user.nome, id);
    if (Number(r.changes) !== 1) return void res.status(409).json({ error: "Esta regra já foi decidida ou não existe." });
    logAudit({ tenantId: null, autorId: user.id, autorNome: user.nome, autorRole: user.role, acao: `regra_nicho_${p.data.estado}`, entidade: "regra_nicho", entidadeId: id, depois: p.data, motivo: "Decisão sobre o que se repete no nicho" });
    res.json({ ok: true, bootstrap: buildBootstrapForUser(req, user) });
  });

  // ---- Porta para outra IA (Claude, Muse) trabalhar pelo MCP, com o acesso de quem entrou ----
  app.get("/api/ia/contatos", requireAuth, requirePermission("leads:read"), (req, res) => {
    const user = (req as AuthedRequest).authUser;
    res.json({
      contatos: listLeads(user.tenantId)
        .filter((l) => canAccessTenant(user, l.tenantId))
        .map((l) => ({ id: l.id, empresa: l.tenantId, nome: l.nome, situacao: l.status, servico: l.servicoInteresse, ultimaMensagemEm: l.ultimaMsgClienteEm, esperandoResposta: l.mensagens.at(-1)?.autor === "cliente" })),
    });
  });
  app.post("/api/ia/contatos/:id/:ferramenta", limite, requireAuth, requirePermission("leads:write"), async (req, res) => {
    const user = (req as AuthedRequest).authUser;
    const lead = buscarLead(String(req.params.id));
    if (!lead) return void res.status(404).json({ error: "Contato não encontrado." });
    if (!canAccessTenant(user, lead.tenantId)) return void res.status(403).json({ error: "Acesso negado a conversa de outra empresa." });
    const nome = String(req.params.ferramenta);
    try {
      if (nome === "propor_resposta") {
        const p = Proposta.parse(req.body);
        const id = novoId("ia");
        const agora = new Date().toISOString();
        const proposta = { ...p, avisos: ["Texto preparado por outra IA. Confira antes de usar."], precisaHumano: true, estado: "sugerida" };
        getDb().prepare("UPDATE ia_decisoes SET estado = 'vencida' WHERE lead_id = ? AND estado = 'sugerida'").run(lead.id);
        getDb()
          .prepare("INSERT INTO ia_decisoes (id, tenant_id, lead_id, origem, provedor, modelo, cerebros_json, proposta_json, estado, criado_em) VALUES (?, ?, ?, 'mcp', 'externo', 'informado por quem chamou', '{}', ?, 'sugerida', ?)")
          .run(id, lead.tenantId, lead.id, JSON.stringify(proposta), agora);
        return void res.json({ resultado: { proposta: id, situacao: "Na tela da equipe. Nada foi enviado." } });
      }
      const resultado = await executarFerramenta(nome, req.body ?? {}, { tenantId: lead.tenantId, leadId: lead.id });
      logAudit({
        tenantId: lead.tenantId, autorId: user.id, autorNome: user.nome, autorRole: user.role, acao: "ferramenta_ia", entidade: "lead", entidadeId: lead.id, motivo: nome, origem: "mcp",
      });
      res.json({ resultado });
    } catch (e) {
      res.status(400).json({ error: e instanceof z.ZodError ? "Campos inválidos para esta ferramenta." : e instanceof Error ? e.message : String(e) });
    }
  });
}
