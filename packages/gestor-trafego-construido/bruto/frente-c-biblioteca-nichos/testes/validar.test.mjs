// Testes do validador e da biblioteca real. Node puro: node --test testes/
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { validarBiblioteca, temPromessaGarantida, contarAfirmacoes } from "../validar.mjs";

const aqui = dirname(fileURLToPath(import.meta.url));
const bibReal = JSON.parse(readFileSync(join(aqui, "..", "biblioteca.json"), "utf8"));
const clone = () => JSON.parse(JSON.stringify(bibReal));
const HOJE = "2026-12-18";

test("biblioteca real passa no validador", () => {
  assert.deepEqual(validarBiblioteca(bibReal, { hoje: HOJE }), []);
});

test("biblioteca real tem os 3 nichos e o molde", () => {
  assert.deepEqual(
    bibReal.nichos.map((n) => n.id),
    ["maquiadora-lara-bh", "pelicula-solar-alpha", "refrigeracao-climatizacao-nyroh", "molde-novo-nicho"],
  );
  const c = contarAfirmacoes(bibReal);
  assert.ok(c.premissa > 0 && c.provado > 0 && c.total === c.premissa + c.provado);
});

test("reprova afirmacao sem fonte", () => {
  const b = clone();
  delete b.nichos[0].icp.itens[0].fonte;
  const erros = validarBiblioteca(b, { hoje: HOJE });
  assert.ok(erros.some((e) => e.includes("fonte")), erros.join("\n"));
});

test("reprova afirmacao sem selo e com selo inventado", () => {
  const b = clone();
  delete b.nichos[0].oferta.itens[0].selo;
  b.nichos[1].icp.itens[0].selo = "quase-certo";
  const erros = validarBiblioteca(b, { hoje: HOJE });
  assert.equal(erros.filter((e) => e.includes("selo")).length >= 2, true, erros.join("\n"));
});

test("reprova premissa sem como_validar e provado sem evidencia", () => {
  const b = clone();
  delete b.nichos[0].canais.itens[0].como_validar;
  delete b.nichos[1].estado.itens[0].evidencia;
  const erros = validarBiblioteca(b, { hoje: HOJE });
  assert.ok(erros.some((e) => e.includes("como_validar")), erros.join("\n"));
  assert.ok(erros.some((e) => e.includes("evidencia")), erros.join("\n"));
});

test("reprova data invalida e data futura", () => {
  const b = clone();
  b.nichos[0].icp.itens[0].data = "17/12/2026";
  b.nichos[0].icp.itens[1].data = "2027-01-01";
  const erros = validarBiblioteca(b, { hoje: HOJE });
  assert.equal(erros.filter((e) => e.includes("data")).length, 2, erros.join("\n"));
});

test("reprova promessa garantida e aceita a mesma frase negada", () => {
  assert.ok(temPromessaGarantida("Resultado garantido em 30 dias para sua empresa"));
  assert.ok(temPromessaGarantida("Primeiro lugar no Google para voce"));
  assert.ok(temPromessaGarantida("A gente garante 20 clientes por mes"));
  assert.equal(temPromessaGarantida("Sem promessa de resultado garantido, nunca garantir posicao"), null);
  assert.equal(temPromessaGarantida("Garantia real do fabricante quando aplicavel"), null);
  const b = clone();
  b.nichos[2].oferta.itens[0].texto += " Retorno garantido para quem assinar.";
  const erros = validarBiblioteca(b, { hoje: HOJE });
  assert.ok(erros.some((e) => e.includes("promessa garantida")), erros.join("\n"));
});

test("reprova secao obrigatoria faltante", () => {
  const b = clone();
  delete b.nichos[0].geo_bairros;
  const erros = validarBiblioteca(b, { hoje: HOJE });
  assert.ok(erros.some((e) => e.includes("geo_bairros")), erros.join("\n"));
});

test("reprova criativo de hipotese selado provado", () => {
  const b = clone();
  const item = b.nichos[0].criativos.hipotese.itens[0];
  item.selo = "provado";
  item.evidencia = "evidencia inventada para o teste";
  delete item.como_validar;
  const erros = validarBiblioteca(b, { hoje: HOJE });
  assert.ok(erros.some((e) => e.includes("criativos.hipotese")), erros.join("\n"));
});

test("reprova conta de economia errada", () => {
  const b = clone();
  b.nichos[0].economia.premissa_declarada.ltgp_brl = 999;
  const erros = validarBiblioteca(b, { hoje: HOJE });
  assert.ok(erros.some((e) => e.includes("ltgp_brl")), erros.join("\n"));
});

test("reprova CAC numerico sem base de ticket, margem e compras", () => {
  const b = clone();
  b.nichos[2].economia.premissa_declarada.cac_max_manual_brl = [100, 200];
  const erros = validarBiblioteca(b, { hoje: HOJE });
  assert.ok(erros.some((e) => e.includes("numero sem base")), erros.join("\n"));
});

test("reprova termo ao mesmo tempo em intencao e negativas", () => {
  const b = clone();
  b.nichos[0].palavras_curioso_negativas.termos.push(b.nichos[0].palavras_intencao.termos[0]);
  const erros = validarBiblioteca(b, { hoje: HOJE });
  assert.ok(erros.some((e) => e.includes("ao mesmo tempo")), erros.join("\n"));
});

test("reprova travessao gigante", () => {
  const b = clone();
  b.nichos[0].icp.itens[0].texto += " \u2014 detalhe";
  const erros = validarBiblioteca(b, { hoje: HOJE });
  assert.ok(erros.some((e) => e.includes("travessao")), erros.join("\n"));
});

test("Alpha continua pausada e sem CPL provado inventado", () => {
  const alpha = bibReal.nichos.find((n) => n.id === "pelicula-solar-alpha");
  const estado = alpha.estado.itens.map((i) => i.texto).join(" ");
  assert.ok(estado.includes("pausada") && estado.includes("260,48") && estado.includes("96 cliques"));
  const provado = alpha.economia.provado.itens.map((i) => i.texto).join(" ");
  assert.ok(provado.includes("nao sao calculaveis"));
});

test("BIBLIOTECA.md gerado existe, cita os 4 itens e nao tem travessao", () => {
  const caminho = join(aqui, "..", "BIBLIOTECA.md");
  assert.ok(existsSync(caminho), "rode node gerar-md.mjs antes dos testes");
  const md = readFileSync(caminho, "utf8");
  for (const id of ["maquiadora-lara-bh", "pelicula-solar-alpha", "refrigeracao-climatizacao-nyroh", "molde-novo-nicho"]) {
    assert.ok(md.includes(id), `BIBLIOTECA.md sem ${id}`);
  }
  assert.ok(md.includes("[premissa]") && md.includes("[provado]"));
  assert.ok(!md.includes("\u2014"));
});
