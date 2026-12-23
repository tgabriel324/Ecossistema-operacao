import assert from "node:assert/strict";
import {
  runAuditorGuardiao,
  runCalculadoraMargem,
  runDedupFila,
  runDiagnosticoSite,
  runValidadorSchemaGeo,
  runVigiaTrafego,
} from "../server/scripts-pool.ts";
import { runInSandbox } from "../server/sandbox.ts";
import { computeAllMargins, getStore } from "../server/store.ts";
import { hashPassword, signToken, verifyPassword, verifyToken } from "../server/auth.ts";

let passed = 0;

async function test(name: string, fn: () => void | Promise<void>) {
  await fn();
  passed += 1;
  console.log(`PASS · ${name}`);
}

async function run() {
  const store = getStore();
  const tenant = store.tenants[0];
  const brain = store.clientBrains.find((b) => b.tenantId === tenant.id)!;

  // 1. SSRF guards in diagnostico-site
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

  // 2. Vigia de trafego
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

  // 3. Calculadora de margem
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

  // 4. Schema JSON-LD GEO
  await test("Validador Schema GEO gera JSON-LD valido", () => {
    const res = runValidadorSchemaGeo(tenant, brain);
    assert.equal(res.ok, true);
    const jsonLd = res.jsonLd as Record<string, unknown>;
    assert.equal(jsonLd["@context"], "https://schema.org");
    assert.ok(Array.isArray(jsonLd["@graph"]) && jsonLd["@graph"].length > 0);
  });

  // 5. Dedup fila + janela 24h WhatsApp + silencio 20h30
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

  // 6. Auditor Guardiao bloqueia promessa proibida
  await test("Guardiao bloqueia promessa proibida no cerebro", () => {
    const forbiddenPhrase = brain.nuncaPrometer[0];
    const res = runAuditorGuardiao(`Atenção: nós garantimos ${forbiddenPhrase} hoje mesmo!`, brain);
    assert.equal(res.aprovado, false);
    assert.ok(Array.isArray(res.avisos) && res.avisos.length > 0);
  });

  // 7. Sandbox seguranca e corretude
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

  // 8. Auth scrypt + HMAC token
  await test("Auth hash/verify e rejeicao de token adulterado", () => {
    const hash = hashPassword("senha-forte-123");
    assert.equal(verifyPassword("senha-forte-123", hash), true);
    assert.equal(verifyPassword("outra-senha", hash), false);

    const token = signToken("thomas@nyroh.local");
    assert.equal(verifyToken(token)?.email, "thomas@nyroh.local");
    assert.equal(verifyToken(`${token}x`), null);
  });

  // 9. Multi-tenant store integrity
  await test("Store multi-tenant isola clientes e calcula margens", () => {
    assert.ok(store.tenants.length >= 3);
    const margins = computeAllMargins(store);
    assert.equal(margins.length, store.tenants.length);
    for (const t of store.tenants) {
      assert.ok(store.clientBrains.some((b) => b.tenantId === t.id));
    }
  });

  console.log(`\nQA CONCLUIDO: ${passed} testes aprovados.`);
}

run().catch((err) => {
  console.error("QA FALHOU:", err);
  process.exit(1);
});
