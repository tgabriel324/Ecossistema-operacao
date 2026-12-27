"use strict";
// Servidor local sem dependencias. So escuta em 127.0.0.1.
// GET  /              front
// GET  /api/dados     dados.json real se existir, senao dados-exemplo.json
// POST /api/decisao   grava decisao em decisoes.jsonl (append, nunca apaga)
// GET  /api/decisoes  rele decisoes.jsonl
// Aprovar aqui NAO gasta, NAO publica e NAO envia. So grava a decisao.
const http = require("http");
const fs = require("fs");
const path = require("path");

const DIR = __dirname;
const PORTA = Number(process.env.PORT || process.env.PORTA || 3000);
const HOST = process.env.HOST || "0.0.0.0";
const ARQ_DECISOES = path.join(DIR, "decisoes.jsonl");

function lerDados() {
  const real = path.join(DIR, "dados.json");
  const arq = fs.existsSync(real) ? real : path.join(DIR, "dados-exemplo.json");
  return JSON.parse(fs.readFileSync(arq, "utf8"));
}
function lerDecisoes() {
  if (!fs.existsSync(ARQ_DECISOES)) return [];
  return fs.readFileSync(ARQ_DECISOES, "utf8").split("\n").filter(Boolean)
    .map((linha, i) => ({ numero: i + 1, ...JSON.parse(linha) }));
}
function json(res, status, obj) {
  const corpo = JSON.stringify(obj);
  res.writeHead(status, { "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store" });
  res.end(corpo);
}

const servidor = http.createServer((req, res) => {
  const url = new URL(req.url, "http://127.0.0.1");
  try {
    if (req.method === "GET" && (url.pathname === "/" || url.pathname === "/index.html")) {
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" });
      return res.end(fs.readFileSync(path.join(DIR, "index.html")));
    }
    if (req.method === "GET" && url.pathname === "/dados-exemplo.json") {
      return json(res, 200, JSON.parse(fs.readFileSync(path.join(DIR, "dados-exemplo.json"), "utf8")));
    }
    if (req.method === "GET" && url.pathname === "/api/dados") return json(res, 200, lerDados());
    if (req.method === "GET" && url.pathname === "/api/decisoes") {
      return json(res, 200, { decisoes: lerDecisoes() });
    }
    if (req.method === "POST" && url.pathname === "/api/decisao") {
      let corpo = "";
      req.on("data", c => { corpo += c; if (corpo.length > 4096) req.destroy(); });
      req.on("end", () => {
        let entrada;
        try { entrada = JSON.parse(corpo); } catch { return json(res, 400, { erro: "json invalido" }); }
        const dados = lerDados();
        if (!dados.decisao || !entrada || entrada.decisaoId !== dados.decisao.id)
          return json(res, 400, { erro: "decisaoId nao confere com a decisao atual" });
        if (!["aprovado", "recusado"].includes(entrada.decisao))
          return json(res, 400, { erro: "decisao deve ser aprovado ou recusado" });
        const registro = {
          decisaoId: entrada.decisaoId,
          decisao: entrada.decisao,
          clienteId: dados.decisao.clienteId,
          valor: dados.decisao.valor,
          canal: dados.decisao.canal,
          publico: dados.decisao.publico,
          textoExato: dados.decisao.textoExato,
          exemplo: !!dados.exemplo,
          gravadoEm: new Date().toISOString()
        };
        fs.appendFileSync(ARQ_DECISOES, JSON.stringify(registro) + "\n");
        const relidas = lerDecisoes();
        const gravado = relidas[relidas.length - 1];
        if (!gravado || gravado.decisao !== registro.decisao || gravado.gravadoEm !== registro.gravadoEm)
          return json(res, 500, { erro: "gravou mas nao releu igual" });
        return json(res, 201, gravado);
      });
      return;
    }
    return json(res, 404, { erro: "nao encontrado" });
  } catch (e) {
    return json(res, 500, { erro: String(e && e.message || e) });
  }
});

if (require.main === module) {
  servidor.listen(PORTA, HOST, () => {
    console.log("Front do dono em http://" + HOST + ":" + PORTA + " (nada publicado)");
  });
}
module.exports = { servidor, lerDados, lerDecisoes };
