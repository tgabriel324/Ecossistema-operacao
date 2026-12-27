/** Testes de ponta a ponta pela API, com banco temporário. */
import assert from "node:assert/strict";
import crypto from "node:crypto";
import fs from "node:fs";
import type { AddressInfo } from "node:net";
import os from "node:os";
import path from "node:path";

const pasta = fs.mkdtempSync(path.join(os.tmpdir(), "nyroh-http-"));
process.env.NYROH_ENV = "demo";
process.env.NYROH_DB_PATH = path.join(pasta, "teste.db");
process.env.SESSION_SECRET = crypto.randomBytes(32).toString("hex");
process.env.META_APP_SECRET = "segredo-meta-de-teste";
process.env.PAYMENT_WEBHOOK_SECRET = "segredo-pagamento-de-teste";
delete process.env.NYROH_NUCLEO_URL;

const { app } = await import("../server.ts");
const { closeDb, conferirAuditoria, getDb, runInTransaction } = await import("../server/db.ts");
const { codigoTotp } = await import("../server/mfa.ts");
const { consumirAprovacao, pedirAprovacao } = await import("../server/aprovacoes.ts");
const { normalizarTelefone } = await import("../server/atendimento.ts");
const { runWorkerTick } = await import("../server/worker.ts");

const srv = app.listen(0, "127.0.0.1");
await new Promise((r) => srv.once("listening", r));
const base = `http://127.0.0.1:${(srv.address() as AddressInfo).port}`;

type Json = any;
async function chama(metodo: string, rota: string, corpo?: unknown, token?: string, extra: Record<string, string> = {}): Promise<{ s: number; j: Json }> {
  const r = await fetch(base + rota, {
    method: metodo,
    headers: { "content-type": "application/json", ...(token ? { authorization: `Bearer ${token}` } : {}), ...extra },
    body: corpo === undefined ? undefined : typeof corpo === "string" ? corpo : JSON.stringify(corpo),
  });
  const t = await r.text();
  let j: Json = t;
  try { j = JSON.parse(t); } catch { /* texto puro */ }
  return { s: r.status, j };
}
const entrar = async (email: string) => (await chama("POST", "/api/auth/demo-switch", { email })).j.token as string;

let ok = 0;
const falhas: string[] = [];
async function teste(nome: string, fn: () => Promise<void> | void) {
  try {
    await fn();
    ok += 1;
    console.log(`PASS · ${nome}`);
  } catch (e) {
    falhas.push(nome);
    console.error(`FALHOU · ${nome}\n`, e instanceof Error ? e.message : e);
  }
}

const thomas = await entrar("thomas@nyroh.local");
const raphael = await entrar("raphael@nyroh.local");
const dono = await entrar("dono@alphapeliculas.local");
const vitor = await entrar("vitor@nyroh.local");

function meta(id: string, de: string, texto: string, numero = "1111111111", extra: Json = {}) {
  return JSON.stringify({
    object: "whatsapp_business_account",
    entry: [{ changes: [{ value: {
      metadata: { phone_number_id: numero },
      contacts: [{ wa_id: de, profile: { name: "Pessoa Teste" } }],
      messages: [{ id, from: de, timestamp: String(Math.floor(Date.now() / 1000)), type: "text", text: { body: texto }, ...extra }],
    } }] }],
  });
}
const assina = (corpo: string) => ({ "x-hub-signature-256": "sha256=" + crypto.createHmac("sha256", "segredo-meta-de-teste").update(corpo).digest("hex") });

await teste("Cliente não recebe custo, hora nem risco internos", async () => {
  const { j } = await chama("GET", "/api/bootstrap", undefined, dono);
  const t = JSON.stringify(j.tenant);
  for (const campo of ["infraBrl", "horasHumanasMes", "custoHoraHumanaBrl", "riscoCancelamento", "motivoRisco", "upgradePotencial"]) assert.ok(!t.includes(campo), campo);
  assert.ok(!("marginReports" in j) && !("costLedger" in j));
});

await teste("Vitor não recebe dado de cliente nem mexe neles", async () => {
  const { j } = await chama("GET", "/api/bootstrap", undefined, vitor);
  for (const k of ["tenants", "clientBrains", "leads", "sales", "quotes", "files", "approvals", "campaigns"]) assert.equal(j[k].length, 0, k);
  assert.equal((await chama("POST", "/api/approvals/dec-alpha-pausa/decide", { status: "aprovado" }, vitor)).s, 403);
});

await teste("Agentes e scripts começam sem histórico inventado", async () => {
  const { j } = await chama("GET", "/api/bootstrap", undefined, thomas);
  assert.ok(j.agents.every((a: Json) => a.execucoes === 0 && !a.ultimaProva));
  assert.ok(j.scriptsLibrary.every((a: Json) => a.execucoes === 0 && !a.ultimoResultado));
});

await teste("Verba interna só o Thomas decide, e uma vez só", async () => {
  assert.equal((await chama("POST", "/api/approvals/dec-alpha-pausa/decide", { status: "aprovado" }, raphael)).s, 403);
  assert.equal((await chama("POST", "/api/approvals/dec-alpha-pausa/decide", { status: "aprovado" }, dono)).s, 403);
  assert.equal((await chama("POST", "/api/approvals/dec-alpha-pausa/decide", { status: "aprovado" }, thomas)).s, 200);
  assert.equal((await chama("POST", "/api/approvals/dec-alpha-pausa/decide", { status: "recusado" }, thomas)).s, 409);
});

await teste("Ninguém da Nyroh dá o sim no lugar do cliente", async () => {
  assert.equal((await chama("POST", "/api/approvals/dec-alpha-desconto/decide", { status: "aprovado" }, thomas)).s, 403);
  assert.equal((await chama("POST", "/api/approvals/dec-alpha-desconto/decide", { status: "aprovado" }, dono)).s, 200);
});

await teste("Aprovação vale para um cliente, um item, um valor e um uso", async () => {
  const id = runInTransaction((db) => pedirAprovacao(db, {
    tenantId: "alpha-peliculas", escopo: "interno", tipo: "gastar", titulo: "Verba de teste", detalhe: "d", previewExato: "p", canal: "Meta Ads",
    valorCentavos: 5000, recurso: "campanha:1", recomendacao: "r",
  }));
  const alvo = { tenantId: "alpha-peliculas", escopo: "interno" as const, tipo: "gastar" as const, recurso: "campanha:1", valorCentavos: 5000, ref: "teste" };
  const usa = (m: Partial<typeof alvo>) => runInTransaction((db) => consumirAprovacao(db, { ...alvo, ...m }));
  assert.throws(() => usa({}), /Falta uma aprovação/);
  assert.equal((await chama("POST", `/api/approvals/${id}/decide`, { status: "aprovado" }, thomas)).s, 200);
  assert.throws(() => usa({ valorCentavos: 5001 }));
  assert.throws(() => usa({ tenantId: "climafrio-bh" }));
  assert.throws(() => usa({ recurso: "campanha:2" }));
  assert.equal(usa({}), id);
  assert.throws(() => usa({}));
});

await teste("Webhook sem assinatura, ou com assinatura errada, não entra", async () => {
  const c = meta("wamid.x1", "5531999990001", "oi");
  assert.equal((await chama("POST", "/api/webhooks/whatsapp", c)).s, 401);
  assert.equal((await chama("POST", "/api/webhooks/whatsapp", c, undefined, { "x-hub-signature-256": "sha256=00" })).s, 401);
  assert.equal((await chama("POST", "/api/webhooks/outro", c)).s, 404);
  const guardado = process.env.PAYMENT_WEBHOOK_SECRET;
  delete process.env.PAYMENT_WEBHOOK_SECRET;
  assert.equal((await chama("POST", "/api/webhooks/billing", { id: "e" })).s, 503);
  process.env.PAYMENT_WEBHOOK_SECRET = guardado;
});

await teste("Mensagem de número sem cliente fica guardada e entra depois, pelo reprocesso", async () => {
  const c = meta("wamid.a1", "553198887777", "Quanto custa a película?");
  const r = await chama("POST", "/api/webhooks/whatsapp", c, undefined, assina(c));
  assert.equal(r.s, 200);
  assert.equal(r.j.paraTentarDeNovo, 1);
  const ev = getDb().prepare("SELECT id, status, corpo_json FROM webhook_events WHERE external_event_id = 'whatsapp:wamid.a1'").get() as Json;
  assert.equal(ev.status, "retry");
  assert.ok(ev.corpo_json.includes("Quanto custa"));
  assert.equal((await chama("POST", "/api/canais", { provider: "whatsapp", contaExterna: "1111111111", tenantId: "alpha-peliculas" }, raphael)).s, 403);
  assert.equal((await chama("POST", "/api/canais", { provider: "whatsapp", contaExterna: "1111111111", tenantId: "alpha-peliculas" }, thomas)).s, 201);
  assert.equal((await chama("POST", `/api/webhook-events/${ev.id}/reprocessar`, {}, thomas)).j.resultado, "processado");
});

await teste("Um contato por telefone, com histórico, e sem repetir mensagem", async () => {
  const c = meta("wamid.a2", "5531998887777", "É para a sala");
  await chama("POST", "/api/webhooks/whatsapp", c, undefined, assina(c));
  assert.equal((await chama("POST", "/api/webhooks/whatsapp", c, undefined, assina(c))).j.repetidos, 1);
  const leads = getDb().prepare("SELECT id FROM leads WHERE telefone = '5531998887777'").all() as Json[];
  assert.equal(leads.length, 1);
  assert.equal((getDb().prepare("SELECT COUNT(*) n FROM messages WHERE lead_id = ?").get(leads[0].id) as Json).n, 2);
  assert.equal(normalizarTelefone("(31) 98888-7777"), "5531988887777");
  assert.equal(normalizarTelefone("abc"), null);
});

await teste("Resposta não aparece como enviada sem o WhatsApp ligado; saída é respeitada", async () => {
  const lead = getDb().prepare("SELECT id FROM leads WHERE telefone = '5531998887777'").get() as Json;
  const r = await chama("POST", `/api/leads/${lead.id}/message`, { texto: "Oi! Qual o tamanho da sala?" }, dono);
  assert.equal(r.s, 200);
  assert.equal(r.j.envio, "registrada");
  assert.ok(r.j.aviso);
  assert.ok((getDb().prepare("SELECT primeira_resposta_min m FROM leads WHERE id = ?").get(lead.id) as Json).m > 0);
  const c = meta("wamid.a3", "5531998887777", "Parar");
  await chama("POST", "/api/webhooks/whatsapp", c, undefined, assina(c));
  assert.equal((await chama("POST", `/api/leads/${lead.id}/message`, { texto: "oi" }, dono)).s, 409);
  const outro = await entrar("dono@climafrio.local");
  assert.equal((await chama("POST", `/api/leads/${lead.id}/message`, { texto: "oi" }, outro)).s, 403);
});

await teste("Venda e perda exigem motivo", async () => {
  const lead = getDb().prepare("SELECT id FROM leads WHERE telefone = '5531998887777'").get() as Json;
  assert.equal((await chama("POST", `/api/leads/${lead.id}/outcome`, { tipo: "venda", valorBrl: 900, descricao: "Sala" }, dono)).s, 400);
  assert.equal((await chama("POST", `/api/leads/${lead.id}/outcome`, { tipo: "venda", valorBrl: 900, descricao: "Sala", motivo: "Respondemos rápido" }, dono)).s, 200);
  const c = meta("wamid.a4", "5531998887777", "Quero fazer o quarto também");
  await chama("POST", "/api/webhooks/whatsapp", c, undefined, assina(c));
  assert.equal((getDb().prepare("SELECT status s FROM leads WHERE id = ?").get(lead.id) as Json).s, "novo", "cliente que volta reabre a mesma conversa");
});

await teste("Pagamento: só com valor certo, uma vez, e avisa o núcleo", async () => {
  const pg = getDb().prepare("SELECT id, valor_brl FROM payments WHERE status = 'atrasado' LIMIT 1").get() as Json;
  const manda = (id: string, value: number) =>
    chama("POST", "/api/webhooks/billing", { id, event: "PAYMENT_RECEIVED", payment: { id: "pay_1", value, externalReference: pg.id } }, undefined, { "asaas-access-token": "segredo-pagamento-de-teste" });
  await manda("evt_1", 1);
  assert.equal((getDb().prepare("SELECT status s FROM payments WHERE id = ?").get(pg.id) as Json).s, "atrasado");
  await manda("evt_2", pg.valor_brl);
  await manda("evt_3", pg.valor_brl);
  assert.equal((getDb().prepare("SELECT status s FROM payments WHERE id = ?").get(pg.id) as Json).s, "pago");
  assert.equal((getDb().prepare("SELECT COUNT(*) n FROM eventos_saida WHERE tipo = 'pagamento.confirmado'").get() as Json).n, 1);
});

await teste("Prazo de resposta é 5 minutos", () => {
  const lead = getDb().prepare("SELECT id FROM leads WHERE telefone = '5531998887777'").get() as Json;
  getDb().prepare("UPDATE leads SET ultima_msg_cliente_em = ?, opt_out = 0 WHERE id = ?").run(new Date(Date.now() - 6 * 60_000).toISOString(), lead.id);
  getDb().prepare("UPDATE messages SET criado_em = ? WHERE lead_id = ?").run(new Date(Date.now() - 6 * 60_000).toISOString(), lead.id);
  assert.ok(runWorkerTick("teste").notificacoesSlaCriadas >= 1);
});

await teste("Peça barrada pelo Guardião não é aprovada, e editar derruba a aprovação", async () => {
  const cria = (conteudo: string) => chama("POST", "/api/assets", { tenantId: "alpha-peliculas", frente: "social", tipo: "post", titulo: "Peça teste", resumo: "Resumo", conteudo }, thomas);
  const ruim = await cria("Resultado garantido! Dobre suas vendas com garantia de 100%.");
  if (!ruim.j.qa.aprovado) assert.equal((await chama("POST", `/api/assets/${ruim.j.id}/review`, { status: "aprovado" }, dono)).s, 409);
  assert.equal((await chama("PATCH", `/api/assets/${ruim.j.id}`, { status: "aprovado" }, thomas)).s, 400);
  getDb().prepare("UPDATE content_assets SET status = 'aprovado' WHERE id = ?").run(ruim.j.id);
  await chama("PATCH", `/api/assets/${ruim.j.id}`, { conteudo: "Texto novo da peça, com outro assunto." }, thomas);
  assert.equal((getDb().prepare("SELECT status s FROM content_assets WHERE id = ?").get(ruim.j.id) as Json).s, "rascunho");
});

await teste("Cinco senhas erradas travam a conta", async () => {
  for (let i = 0; i < 5; i++) assert.equal((await chama("POST", "/api/auth/login", { email: "luiz@nyroh.local", password: "errada" })).s, 401);
  assert.equal((await chama("POST", "/api/auth/login", { email: "luiz@nyroh.local", password: "nyroh-demo-2026" })).s, 429);
});

await teste("Produção: segunda etapa obrigatória, código não repete, sem segredo não sobe", async () => {
  process.env.NYROH_ENV = "production";
  try {
    const l = await chama("POST", "/api/auth/login", { email: "thomas@nyroh.local", password: "nyroh-demo-2026" });
    assert.equal((await chama("GET", "/api/bootstrap", undefined, l.j.token)).s, 401);
    assert.equal((await chama("GET", "/api/auth/status", undefined, l.j.token)).j.mfaPendente, true);
    const ini = await chama("POST", "/api/auth/mfa/iniciar", {}, l.j.token);
    const agora = Math.floor(Date.now() / 30_000);
    const conf = await chama("POST", "/api/auth/mfa/confirmar", { codigo: codigoTotp(ini.j.segredo, agora) }, l.j.token);
    assert.equal(conf.j.reservas.length, 8);
    assert.equal((await chama("GET", "/api/bootstrap", undefined, conf.j.token)).s, 200);
    assert.equal((await chama("GET", "/api/bootstrap", undefined, l.j.token)).s, 401, "sessão anterior cai");
    const l2 = await chama("POST", "/api/auth/login", { email: "thomas@nyroh.local", password: "nyroh-demo-2026" });
    assert.ok(l2.j.desafio && !l2.j.token);
    assert.equal((await chama("GET", "/api/bootstrap", undefined, l2.j.desafio)).s, 401);
    assert.equal((await chama("POST", "/api/auth/mfa/entrar", { desafio: l2.j.desafio, codigo: codigoTotp(ini.j.segredo, agora) })).s, 401, "código já usado");
    const ent = await chama("POST", "/api/auth/mfa/entrar", { desafio: l2.j.desafio, codigo: conf.j.reservas[0] });
    assert.equal(ent.s, 200);
    assert.equal((await chama("POST", "/api/auth/mfa/entrar", { desafio: l2.j.desafio, codigo: conf.j.reservas[0] })).s, 401, "reserva é de uso único");
    assert.equal((await chama("POST", "/api/auth/demo-switch", { email: "thomas@nyroh.local" })).s, 403);
    const { validarProducao } = await import("../server/config.ts");
    const s = process.env.SESSION_SECRET;
    process.env.SESSION_SECRET = "curto";
    assert.throws(() => validarProducao(), /SESSION_SECRET/);
    process.env.SESSION_SECRET = s;
  } finally {
    process.env.NYROH_ENV = "demo";
  }
});

await teste("Auditoria: corrente íntegra e registro que não se apaga", () => {
  const r = conferirAuditoria();
  assert.ok(r.registros > 10);
  assert.equal(r.quebradoEm, null);
  assert.throws(() => getDb().exec("DELETE FROM audit_logs"), /auditoria/);
  assert.throws(() => getDb().exec("UPDATE audit_logs SET motivo = 'x'"), /auditoria/);
});

//__MAIS_TESTES__

srv.close();
srv.closeAllConnections();
closeDb();
fs.rmSync(pasta, { recursive: true, force: true });
console.log(`\nHTTP: ${ok} passaram, ${falhas.length} falharam.`);
process.exit(falhas.length ? 1 : 0);
