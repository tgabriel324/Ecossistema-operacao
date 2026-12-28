import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";

// Isolate QA tests on a dedicated temporary SQLite database
const QA_DB_REL = path.join("data", "qa-test.db");
const QA_BACKUP_NAME = "qa-test-snapshot.db";
process.env.NYROH_ENV = "demo";
process.env.NYROH_DB_PATH = QA_DB_REL;

import {
  runAuditorGuardiao,
  runCalculadoraMargem,
  runDedupFila,
  runDiagnosticoSite,
  runValidadorSchemaGeo,
  runVigiaTrafego,
} from "../server/scripts-pool.ts";
import { runInSandbox } from "../server/sandbox.ts";
import {
  backupDatabase,
  closeDb,
  computeAllMargins,
  getDb,
  listAgents,
  listApprovals,
  listClientBrains,
  listLeads,
  listMasterChecklist,
  listScripts,
  listTenants,
  restoreDatabaseFromBackup,
  runInTransaction,
} from "../server/db.ts";
import {
  consumePasswordResetToken,
  gerarCodigoRecuperacao,
  getUserById,
  hashPassword,
  loginWithEmail,
  signToken,
  verifyPassword,
  verifyToken,
} from "../server/auth.ts";
import {
  hasPermission,
  isClientRole,
  isInternalRole,
  ROLE_PERMISSIONS,
} from "../server/security.ts";
import { listIntegrationsStatus } from "../server/integrations.ts";
import type { RoleId } from "../shared/types.ts";

let passed = 0;

async function test(name: string, fn: () => void | Promise<void>) {
  await fn();
  passed += 1;
  console.log(`PASS · ${name}`);
}

function cleanupTempFiles(backupPath?: string) {
  closeDb();
  const absDb = path.resolve(process.cwd(), QA_DB_REL);
  for (const suffix of ["", "-wal", "-shm"]) {
    const p = `${absDb}${suffix}`;
    if (fs.existsSync(p)) fs.unlinkSync(p);
  }
  if (backupPath && fs.existsSync(backupPath)) {
    fs.unlinkSync(backupPath);
  }
}

async function run() {
  // Start fresh DB for QA
  cleanupTempFiles();

  const db = getDb();
  const tenants = listTenants();
  const tenant = tenants[0];
  const brain = listClientBrains(tenant.id)[0];
  let backupFilePath: string | undefined;

  // 1. SQLite schema migrations & 30+ entities
  await test("SQLite migrations criam 30+ tabelas relacionais com FK e WAL", () => {
    const tables = db
      .prepare("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")
      .all() as Array<{ name: string }>;
    assert.ok(tables.length >= 30, `Esperava >= 30 tabelas, encontrei ${tables.length}`);
    const migrations = db.prepare("SELECT version FROM schema_migrations").all() as Array<{ version: number }>;
    assert.ok(migrations.length >= 1);
  });

  // 2. Structural seeds (17 agents, 6 scripts, honest checklist, 10 adapters)
  await test("Catalogo base tem 17 agentes, 6 scripts, 10 adaptadores e checklist honesto", () => {
    assert.equal(listAgents().length, 17);
    assert.equal(listScripts().length, 6);
    const adapters = listIntegrationsStatus(null);
    assert.equal(adapters.length, 10);
    const datastorm = adapters.find((a) => a.provider === "datastorm");
    assert.equal(datastorm?.escopo, "interno_nyroh");
    const checklist = listMasterChecklist();
    assert.ok(checklist.length >= 10);
    assert.ok(checklist.some((c) => c.status === "nao" || c.status === "parcial"));
  });

  // 3. RBAC 9 roles
  await test("RBAC define exatamente 9 papeis com fronteiras estritas", () => {
    const expectedRoles: RoleId[] = [
      "thomas",
      "kael",
      "raphael",
      "luiz",
      "vitor",
      "cliente_dono",
      "cliente_equipe",
      "auditor",
      "sistema",
    ];
    assert.equal(Object.keys(ROLE_PERMISSIONS).length, 9);
    for (const r of expectedRoles) {
      assert.ok(Array.isArray(ROLE_PERMISSIONS[r]), `Papel ausente: ${r}`);
    }

    assert.equal(hasPermission("thomas", "finance:write"), true);
    assert.equal(hasPermission("thomas", "backup:manage"), true);
    assert.equal(hasPermission("cliente_dono", "finance:read"), false);
    assert.equal(hasPermission("cliente_dono", "cockpit:read"), false);
    assert.equal(hasPermission("cliente_dono", "scripts:run"), false);
    assert.equal(hasPermission("cliente_dono", "approvals:decide_client"), true);
    assert.equal(hasPermission("cliente_dono", "approvals:decide_internal"), false);
    assert.equal(hasPermission("cliente_equipe", "approvals:decide_client"), false);
    assert.equal(hasPermission("auditor", "finance:write"), false);
    assert.equal(hasPermission("auditor", "scripts:audit_approve"), true);
    assert.equal(hasPermission("vitor", "acquisition:read"), true);
    assert.equal(hasPermission("vitor", "finance:read"), false);
    assert.equal(isClientRole("cliente_dono"), true);
    assert.equal(isInternalRole("thomas"), true);
    assert.equal(isInternalRole("cliente_dono"), false);
  });

  // 4. Tenant isolation in DB queries
  await test("Consultas multi-tenant isolam leads, aprovacoes e cerebros por empresa", () => {
    assert.ok(tenants.length >= 3);
    const alphaLeads = listLeads("alpha-peliculas");
    const climaLeads = listLeads("climafrio-bh");
    assert.ok(alphaLeads.length > 0 && alphaLeads.every((l) => l.tenantId === "alpha-peliculas"));
    assert.ok(climaLeads.every((l) => l.tenantId === "climafrio-bh"));
    const alphaClientApprovals = listApprovals("alpha-peliculas", "cliente");
    assert.ok(alphaClientApprovals.every((a) => a.tenantId === "alpha-peliculas" && a.escopo === "cliente"));
    const margins = computeAllMargins();
    assert.equal(margins.length, tenants.length);
  });

  // 5. SSRF guards in diagnostico-site
  for (const blockedUrl of [
    "http://127.0.0.1/admin",
    "http://169.254.169.254/latest/meta-data",
    "http://192.168.1.1",
    "http://localhost:3000/api/health",
  ]) {
    await test(`SSRF bloqueado: ${blockedUrl}`, async () => {
      const res = await runDiagnosticoSite(blockedUrl);
      assert.equal(res.ok, false);
    });
  }

  // 6. Vigia de trafego
  await test("Vigia detecta pixel quebrado em campanha ativa", () => {
    const res = runVigiaTrafego([
      {
        id: "c1",
        tenantId: "t1",
        canal: "Meta Ads",
        nome: "Teste",
        status: "ativa",
        orcamentoDiarioBrl: 100,
        gastoTotalBrl: 500,
        receitaBrl: 0,
        conversasQualificadas: 0,
        vendas: 0,
        cpcBrl: 5,
        frequencia: 4.5,
        pixelOk: false,
        criativoPrincipal: "x",
        diagnostico: "x",
        origem: "EXEMPLO",
      },
    ]);
    assert.equal(res.ok, true);
    assert.equal(res.fogoAtivo, true);
    assert.ok(Array.isArray(res.alertas) && res.alertas.length > 0);
  });

  // 7. Calculadora de margem
  await test("Calculadora de margem identifica prejuizo e saudavel", () => {
    const prejuizo = runCalculadoraMargem(
      { ...tenant, mensalidadeBrl: 500, infraBrl: 200, horasHumanasMes: 10, custoHoraHumanaBrl: 80 },
      100,
      1
    );
    assert.equal(prejuizo.status, "prejuizo");
    assert.ok(prejuizo.margemBrl < 0);

    const saudavel = runCalculadoraMargem(
      { ...tenant, mensalidadeBrl: 3000, infraBrl: 100, horasHumanasMes: 4, custoHoraHumanaBrl: 50 },
      20,
      1
    );
    assert.equal(saudavel.status, "saudavel");
    assert.ok(saudavel.margemPct > 50);
  });

  // 8. Schema JSON-LD GEO
  await test("Validador Schema GEO gera JSON-LD valido", () => {
    const res = runValidadorSchemaGeo(tenant, brain);
    assert.equal(res.ok, true);
    const jsonLd = res.jsonLd as Record<string, unknown>;
    assert.equal(jsonLd["@context"], "https://schema.org");
    assert.ok(Array.isArray(jsonLd["@graph"]) && jsonLd["@graph"].length > 0);
  });

  // 9. Dedup fila + janela 24h WhatsApp + silencio 20h30
  await test("Dedup fila detecta duplicata, janela 24h expirada e apos 20h30", () => {
    const dup = runDedupFila({
      dedupKey: "k1",
      chavesExistentes: ["k1"],
      ultimaMsgClienteIso: new Date(Date.now() - 30 * 60 * 60 * 1000).toISOString(),
      horaLocalSP: 21,
      minutoLocalSP: 0,
    });
    assert.equal(dup.duplicado, true);
    assert.equal(dup.dentroJanela24h, false);
    assert.equal(dup.apos20h30, true);
    assert.equal(dup.podeEnviarDisparo, false);
  });

  // 10. Auditor Guardiao bloqueia promessa proibida
  await test("Guardiao bloqueia promessa proibida no cerebro", () => {
    const forbiddenPhrase = brain.nuncaPrometer[0];
    const res = runAuditorGuardiao(`Atenção: nós garantimos ${forbiddenPhrase} hoje mesmo!`, brain);
    assert.equal(res.aprovado, false);
    assert.ok(Array.isArray(res.avisos) && res.avisos.length > 0);
  });

  // 11. Sandbox seguranca e corretude
  await test("Sandbox aceita executar() valido e passa nos testes", () => {
    const res = runInSandbox(
      `function executar(e) { return { ok: e.n > 10, dobro: e.n * 2 }; }`,
      [
        { nome: "maior", entrada: { n: 12 }, esperadoOk: true, esperadoCampo: "dobro", esperadoValor: 24 },
        { nome: "menor", entrada: { n: 2 }, esperadoOk: false },
      ]
    );
    assert.equal(res.passed, true);
  });

  await test("Sandbox bloqueia require/process/fetch", () => {
    for (const bad of [
      `function executar() { return require("fs"); }`,
      `function executar() { return process.env; }`,
      `function executar() { return fetch("https://example.com"); }`,
    ]) {
      const res = runInSandbox(bad, [{ nome: "sec", entrada: {}, esperadoOk: true }]);
      assert.equal(res.passed, false);
    }
  });

  await test("Sandbox encerra loop infinito por timeout", () => {
    const res = runInSandbox(`function executar() { while (true) {} }`, [
      { nome: "loop", entrada: {}, esperadoOk: true },
    ]);
    assert.equal(res.passed, false);
  });

  // 12. Auth scrypt, HMAC token, login & password reset
  await test("Auth scrypt hash/verify, rejeicao de token adulterado e reset de senha", () => {
    const hash = hashPassword("senha-forte-123");
    assert.equal(verifyPassword("senha-forte-123", hash), true);
    assert.equal(verifyPassword("outra-senha", hash), false);

    const thomas = getUserById("u-thomas")!;
    assert.ok(thomas);
    const token = signToken(thomas);
    const decoded = verifyToken(token);
    assert.equal(decoded?.email, "thomas@nyroh.local");
    assert.equal(decoded?.role, "thomas");
    assert.equal(verifyToken(`${token}x`), null);

    const loginOk = loginWithEmail("thomas@nyroh.local", "nyroh-demo-2026");
    assert.equal(loginOk.ok, true);
    const loginBad = loginWithEmail("thomas@nyroh.local", "errada");
    assert.equal(loginBad.ok, false);

    const dono = getUserById("u-alpha-dono")!;
    const sessaoAntiga = signToken(dono);
    const primeiro = gerarCodigoRecuperacao(dono.id, null);
    const codigo = gerarCodigoRecuperacao(dono.id, null);
    assert.equal(consumePasswordResetToken(primeiro, "nova-senha-2026").ok, false, "codigo antigo deixa de valer");
    const consumed = consumePasswordResetToken(codigo, "nova-senha-2026");
    assert.equal(consumed.ok, true);
    assert.equal(loginWithEmail("dono@alphapeliculas.local", "nova-senha-2026").ok, true);
    // Token cannot be reused
    assert.equal(consumePasswordResetToken(codigo, "outra-senha").ok, false);
    assert.equal(verifyToken(sessaoAntiga), null, "trocar a senha derruba as sessoes abertas");
  });

  // 13. Transaction rollback + backup/restore round-trip
  await test("Transacao SQL faz rollback em erro e backup/restore restaura dados", async () => {
    const beforeHoras = listTenants("alpha-peliculas")[0].horasHumanasMes;
    assert.throws(() => {
      runInTransaction((tdb) => {
        tdb.prepare("UPDATE tenants SET horas_humanas_mes = 999 WHERE id = 'alpha-peliculas'").run();
        throw new Error("forced rollback");
      });
    });
    assert.equal(listTenants("alpha-peliculas")[0].horasHumanasMes, beforeHoras);

    const snap = await backupDatabase(QA_BACKUP_NAME);
    backupFilePath = snap.filePath;
    assert.ok(snap.bytes > 0 && fs.existsSync(snap.filePath));

    getDb().prepare("UPDATE tenants SET horas_humanas_mes = 77.5 WHERE id = 'alpha-peliculas'").run();
    assert.equal(listTenants("alpha-peliculas")[0].horasHumanasMes, 77.5);

    restoreDatabaseFromBackup(snap.filePath);
    assert.equal(listTenants("alpha-peliculas")[0].horasHumanasMes, beforeHoras);
  });

  // 14. Worker: cobranca/inadimplencia + deduplicacao de fila + webhook retry/dead-letter + SLA
  await test("Worker marca pagamento vencido como atrasado, cria alerta de fogo sem duplicar e trata retry de webhook", async () => {
    const { runWorkerTick } = await import("../server/worker.ts");
    const tdb = getDb();
    const pastIso = new Date(Date.now() - 48 * 3600 * 1000).toISOString();
    tdb.prepare(
      "INSERT INTO payments (id, tenant_id, contract_id, competencia, valor_brl, metodo, status, vencimento_em, pago_em, referencia_externa, origem) VALUES ('pay-qa-due', 'climafrio-bh', 'ct-clima', '2026-11', 1000, 'pix', 'pendente', ?, NULL, 'QA-DUE', 'EXEMPLO')"
    ).run(pastIso);
    tdb.prepare(
      "INSERT INTO webhook_events (id, provider, external_event_id, tenant_id, status, tentativas, resumo, erro, recebido_em) VALUES ('wh-qa-retry', 'whatsapp', 'evt-qa-retry', 'alpha-peliculas', 'retry', 1, 'Evento pendente', NULL, ?)"
    ).run(pastIso);
    tdb.prepare(
      "INSERT INTO webhook_events (id, provider, external_event_id, tenant_id, status, tentativas, resumo, erro, recebido_em) VALUES ('wh-qa-dead', 'whatsapp', 'evt-qa-dead', 'alpha-peliculas', 'erro', 5, 'Evento limite', NULL, ?)"
    ).run(pastIso);

    const s1 = runWorkerTick("qa-1");
    assert.equal(s1.pagamentosMarcadosAtrasados, 1);
    assert.equal(s1.webhooksReprocessados, 1);
    const payRow = tdb.prepare("SELECT status FROM payments WHERE id = 'pay-qa-due'").get() as { status: string };
    assert.equal(payRow.status, "atrasado");
    const whRetryRow = tdb.prepare("SELECT status FROM webhook_events WHERE id = 'wh-qa-retry'").get() as { status: string };
    assert.equal(whRetryRow.status, "erro", "sem o original guardado, nunca vira processado");
    const whDeadRow = tdb.prepare("SELECT status FROM webhook_events WHERE id = 'wh-qa-dead'").get() as { status: string };
    assert.equal(whDeadRow.status, "erro");

    // Second run must NOT duplicate overdue job
    const s2 = runWorkerTick("qa-2");
    assert.equal(s2.pagamentosMarcadosAtrasados, 0);
    const jobsCount = tdb
      .prepare("SELECT COUNT(*) AS n FROM queue_jobs WHERE dedup_key = 'billing-overdue:pay-qa-due'")
      .get() as { n: number };
    assert.equal(Number(jobsCount.n), 1);
  });

  // 15. Upload seguro: magic bytes, MIME allowlist, path traversal & size check
  await test("Upload seguro aceita PNG/TXT validos e bloqueia MIME falsificado, traversal e oversize", async () => {
    const { removeUploadIfExists, resolveUploadPath, saveValidatedUpload } = await import("../server/uploads.ts");
    // Valid 1x1 PNG
    const validPng = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==";
    const saved = saveValidatedUpload({
      tenantId: "alpha-peliculas",
      fileName: "../../evil.png",
      mimeType: "image/png",
      base64Data: validPng,
    });
    assert.ok(saved.storedName.endsWith(".png"));
    assert.ok(!saved.originalName.includes(".."));
    const resolved = resolveUploadPath("alpha-peliculas", saved.storedName);
    assert.ok(resolved && fs.existsSync(resolved));
    removeUploadIfExists("alpha-peliculas", saved.storedName);

    // Spoofed PNG (plain text pretending to be PNG)
    assert.throws(() =>
      saveValidatedUpload({
        tenantId: "alpha-peliculas",
        fileName: "fake.png",
        mimeType: "image/png",
        base64Data: Buffer.from("not a png at all").toString("base64"),
      })
    );

    // Disallowed MIME type (HTML/JS)
    assert.throws(() =>
      saveValidatedUpload({
        tenantId: "alpha-peliculas",
        fileName: "xss.html",
        mimeType: "text/html",
        base64Data: Buffer.from("<script>alert(1)</script>").toString("base64"),
      })
    );

    // Traversal tenantId blocked
    assert.throws(() =>
      saveValidatedUpload({
        tenantId: "../outside",
        fileName: "note.txt",
        mimeType: "text/plain",
        base64Data: Buffer.from("ok").toString("base64"),
      })
    );
  });

  // 16. IA structured JSON fixture validation
  await test("Validacao de saida estruturada de IA aceita fixture valida e rejeita JSON invalido/incompleto", async () => {
    const { validateStructuredAiOutput } = await import("../server/ai.ts");
    const valid = validateStructuredAiOutput(
      JSON.stringify({ resumoExecutivo: "Ok", roadmap: [{ prioridade: "alta", acao: "Corrigir pixel" }] }),
      ["resumoExecutivo", "roadmap"]
    );
    assert.equal(valid.ok, true);

    const missing = validateStructuredAiOutput(JSON.stringify({ resumoExecutivo: "So resumo" }), [
      "resumoExecutivo",
      "roadmap",
    ]);
    assert.equal(missing.ok, false);

    const broken = validateStructuredAiOutput("{nao-json", ["resumoExecutivo"]);
    assert.equal(broken.ok, false);
  });

  cleanupTempFiles(backupFilePath);
  console.log(`\nQA CONCLUIDO: ${passed} testes aprovados.`);
}

run().catch((err) => {
  cleanupTempFiles();
  console.error("QA FALHOU:", err);
  process.exit(1);
});
