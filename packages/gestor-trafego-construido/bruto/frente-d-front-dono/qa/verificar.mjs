// QA clicavel do front do dono. Roda em copia de teste (qa/execucao-teste)
// para nao gravar decisao no registro que Thomas abre.
// Uso: node qa/verificar.mjs
import { spawn, execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const RAIZ = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const TESTE = path.join(RAIZ, "qa", "execucao-teste");
const PORTA = 4179, CDP = 9229;
const CHROME = process.env.CHROME ||
  path.join(process.env.HOME, ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome");
const dormir = ms => new Promise(r => setTimeout(r, ms));
const resultados = [];
function conferir(nome, ok, detalhe = "") {
  resultados.push({ nome, ok: !!ok, detalhe });
  console.log((ok ? "PASS" : "FAIL") + " " + nome + (detalhe ? " | " + detalhe : ""));
}

fs.mkdirSync(TESTE, { recursive: true });
for (const f of ["index.html", "server.js", "dados-exemplo.json"])
  fs.copyFileSync(path.join(RAIZ, f), path.join(TESTE, f));
try { fs.unlinkSync(path.join(TESTE, "decisoes.jsonl")); } catch {}

const servidor = spawn("node", ["server.js"], {
  cwd: TESTE, env: { ...process.env, PORTA: String(PORTA) }, stdio: "ignore" });
const logChrome = fs.openSync(path.join(TESTE, "chrome.log"), "w");
const chrome = spawn(CHROME, ["--headless=new", "--no-sandbox", "--disable-gpu",
  "--disable-extensions", "--no-first-run",
  "--remote-debugging-port=" + CDP, "--window-size=1600,1000",
  "--user-data-dir=" + path.join(TESTE, "perfil-chrome-" + Date.now()), "about:blank"],
  { stdio: ["ignore", logChrome, logChrome] });

let ws, seq = 0;
const pendentes = new Map();
function cdp(metodo, params = {}) {
  const id = ++seq;
  ws.send(JSON.stringify({ id, method: metodo, params }));
  return new Promise((resolve, reject) => pendentes.set(id, { resolve, reject }));
}
async function avaliar(expr) {
  const r = await cdp("Runtime.evaluate",
    { expression: expr, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails).slice(0, 400));
  return r.result.value;
}
async function foto(arquivo) {
  const r = await cdp("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync(path.join(RAIZ, "qa", arquivo), Buffer.from(r.data, "base64"));
}
async function esperarTexto(seletor, trecho, tentativas = 40) {
  for (let i = 0; i < tentativas; i++) {
    const t = await avaliar(
      `document.querySelector(${JSON.stringify(seletor)})?.textContent || ""`);
    if (t.includes(trecho)) return t;
    await dormir(150);
  }
  return "";
}

try {
  for (let i = 0; i < 50; i++) {
    try { if ((await fetch(`http://127.0.0.1:${PORTA}/api/dados`)).ok) break; } catch {}
    await dormir(150);
  }
  let alvo;
  for (let i = 0; i < 200 && !alvo; i++) {
    try {
      const lista = await (await fetch(`http://127.0.0.1:${CDP}/json/list`)).json();
      alvo = lista.find(a => a.type === "page");
    } catch {}
    if (!alvo) await dormir(150);
  }
  ws = new WebSocket(alvo.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener("open", r, { once: true }));
  ws.addEventListener("message", ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pendentes.has(m.id)) { pendentes.get(m.id).resolve(m.result); pendentes.delete(m.id); }
  });
  await cdp("Page.enable");
  await cdp("Emulation.setDeviceMetricsOverride",
    { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });
  await cdp("Page.navigate", { url: `http://127.0.0.1:${PORTA}/` });
  for (let i = 0; i < 60; i++) {
    if (await avaliar(`document.querySelectorAll(".aba").length === 3`)) break;
    await dormir(150);
  }
  await esperarTexto("#lucro", "1.240");

  const tela = await avaliar(`({
    gastou: document.getElementById("gastou").textContent,
    voltou: document.getElementById("voltou").textContent,
    lucro: document.getElementById("lucro").textContent,
    cac: document.getElementById("cac").textContent,
    conversas: document.getElementById("conversas").textContent,
    reservas: document.getElementById("reservas").textContent,
    selo: document.getElementById("selo-exemplo").textContent,
    decisao: document.getElementById("decisao-pergunta")?.textContent || "",
    criativo: document.getElementById("criativo-titulo").textContent,
    morta: document.getElementById("morta-titulo").textContent,
    vigia: document.getElementById("vigia-texto").textContent,
    abas: [...document.querySelectorAll(".aba")].map(a => a.textContent.trim()),
    travessao: document.body.innerText.includes("\\u2014")
  })`);
  conferir("hero gastou/voltou/lucro", tela.gastou === "R$ 380" && tela.voltou === "R$ 1.620" && tela.lucro === "R$ 1.240", JSON.stringify(tela));
  conferir("cac, conversas, reservas", tela.cac === "R$ 42" && tela.conversas === "18" && tela.reservas === "9");
  conferir("selo EXEMPLO visivel", tela.selo === "EXEMPLO");
  conferir("uma decisao esperando sim", tela.decisao.includes("Escalar o criativo"));
  conferir("criativo que vende e campanha morta", tela.criativo.includes("Antes e depois") && tela.morta.includes("Alpha"));
  conferir("vigia sem fogo", tela.vigia.includes("Sem fogo"));
  conferir("abas Todos, Lara, Alpha pausada", tela.abas.length === 3 && tela.abas[2].includes("pausada"), tela.abas.join(" / "));
  conferir("sem travessao gigante", tela.travessao === false);
  await foto("print-front.png");

  await avaliar(`document.querySelector('[data-cliente="alpha"]').click()`);
  await dormir(200);
  const alpha = await avaliar(`({
    lucro: document.getElementById("lucro").textContent,
    corpo: document.getElementById("decisao-corpo").textContent })`);
  conferir("aba Alpha pausada, lucro negativo, sem decisao",
    alpha.lucro === "-R$ 260" && alpha.corpo.includes("pausada"), alpha.lucro);
  await avaliar(`document.querySelector('[data-cliente="lara"]').click()`);
  await dormir(200);
  const lara = await avaliar(`document.getElementById("lucro").textContent`);
  conferir("aba Lara lucro proprio", lara === "R$ 1.500", lara);
  await avaliar(`document.querySelector('[data-cliente="todos"]').click()`);
  await dormir(200);

  await avaliar(`document.getElementById("btn-aprovar").click()`);
  const gravada = await esperarTexto("#decisao-gravada", "Gravado e relido");
  conferir("aprovar grava e rele na tela", gravada.includes("Aprovado") && gravada.includes("Gravado e relido"), gravada.trim());
  const decisoes1 = await (await fetch(`http://127.0.0.1:${PORTA}/api/decisoes`)).json();
  conferir("servidor rele decisao aprovada com valor, canal, publico e texto",
    decisoes1.decisoes.length === 1 && decisoes1.decisoes[0].decisao === "aprovado" &&
    decisoes1.decisoes[0].valor === 50 && !!decisoes1.decisoes[0].canal &&
    !!decisoes1.decisoes[0].publico && !!decisoes1.decisoes[0].textoExato &&
    decisoes1.decisoes[0].exemplo === true,
    JSON.stringify(decisoes1.decisoes[0] || {}));
  await foto("print-decisao-gravada.png");

  await cdp("Page.navigate", { url: `http://127.0.0.1:${PORTA}/` });
  const aposRecarregar = await esperarTexto("#decisao-gravada", "Aprovado");
  conferir("decisao persiste apos recarregar", aposRecarregar.includes("Aprovado"));

  await avaliar(`document.getElementById("btn-mudar").click()`);
  await dormir(150);
  await avaliar(`document.getElementById("btn-recusar").click()`);
  const recusada = await esperarTexto("#decisao-gravada", "Recusado");
  const decisoes2 = await (await fetch(`http://127.0.0.1:${PORTA}/api/decisoes`)).json();
  conferir("mudar para recusar grava novo registro sem apagar o anterior",
    recusada.includes("Recusado") && decisoes2.decisoes.length === 2 &&
    decisoes2.decisoes[1].decisao === "recusado");

  const invalida = await fetch(`http://127.0.0.1:${PORTA}/api/decisao`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ decisaoId: "outra", decisao: "aprovado" }) });
  conferir("decisao invalida e recusada pelo servidor", invalida.status === 400);

  await cdp("Page.navigate", { url: `http://127.0.0.1:${PORTA}/?exemplo=fogo` });
  await esperarTexto("#vigia-texto", "FOGO");
  const fogo = await avaliar(`document.getElementById("vigia").className`);
  conferir("estado de fogo do vigia", fogo.includes("fogo"), fogo);
  await foto("print-fogo.png");

  await cdp("Emulation.setDeviceMetricsOverride",
    { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
  await cdp("Page.navigate", { url: `http://127.0.0.1:${PORTA}/` });
  await esperarTexto("#lucro", "1.240");
  await dormir(300);
  await foto("print-celular.png");
  const semRolagemLateral = await avaliar(
    `document.documentElement.scrollWidth <= window.innerWidth + 1`);
  conferir("celular sem rolagem lateral", semRolagemLateral);
} finally {
  try { ws && ws.close(); } catch {}
  chrome.kill(); servidor.kill();
}

const falhas = resultados.filter(r => !r.ok);
fs.writeFileSync(path.join(RAIZ, "qa", "resultado-verificacao.json"),
  JSON.stringify({ quando: new Date().toISOString(), total: resultados.length,
    passaram: resultados.length - falhas.length, resultados }, null, 2));
console.log(`\n${resultados.length - falhas.length}/${resultados.length} passaram`);
process.exit(falhas.length ? 1 : 0);
