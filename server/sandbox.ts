import vm from "node:vm";
import type { ScriptTestCase } from "../shared/types.ts";

export interface SandboxRunResult {
  passed: boolean;
  results: Array<{
    nome: string;
    ok: boolean;
    output: unknown;
    error?: string;
  }>;
  summary: string;
}

const FORBIDDEN_PATTERNS = [
  /\brequire\s*\(/,
  /\bimport\s+/,
  /\bprocess\b/,
  /\bglobalThis\b/,
  /\bchild_process\b/,
  /\bfetch\s*\(/,
  /\beval\s*\(/,
  /\bFunction\s*\(/,
  /\bfs\b/,
];

/** Executes an untrusted generated script in a stripped Node VM context with no network, fs, or process access */
export function runInSandbox(code: string, testes: ScriptTestCase[]): SandboxRunResult {
  for (const pat of FORBIDDEN_PATTERNS) {
    if (pat.test(code)) {
      return {
        passed: false,
        results: [],
        summary: `Bloqueado na sandbox: padrao proibido detectado (${pat.source}).`,
      };
    }
  }

  const results: SandboxRunResult["results"] = [];
  for (const t of testes) {
    try {
      const safeContext = vm.createContext(
        Object.freeze({
          entrada: JSON.parse(JSON.stringify(t.entrada)),
          Math,
          JSON,
          Date,
          Number,
          String,
          Boolean,
          Array,
          Object,
          RegExp,
        })
      );

      // Generated code must define `function executar(entrada) { ... }`
      const wrapped = `"use strict";\n${code}\nif (typeof executar !== "function") { throw new Error("Defina function executar(entrada)"); }\nexecutar(entrada);`;
      const script = new vm.Script(wrapped, { filename: "sandbox-candidate.js" });
      const output = script.runInContext(safeContext, { timeout: 400 });

      let ok = true;
      let errorMsg: string | undefined;

      if (typeof output !== "object" || output === null) {
        ok = false;
        errorMsg = "Retorno deve ser um objeto JSON.";
      } else {
        const outObj = output as Record<string, unknown>;
        if (Boolean(outObj.ok) !== t.esperadoOk) {
          ok = false;
          errorMsg = `Esperado ok=${String(t.esperadoOk)}, recebeu ok=${String(outObj.ok)}.`;
        }
        if (ok && t.esperadoCampo && t.esperadoValor !== undefined) {
          if (outObj[t.esperadoCampo] !== t.esperadoValor) {
            ok = false;
            errorMsg = `Campo "${t.esperadoCampo}": esperado ${JSON.stringify(t.esperadoValor)}, recebeu ${JSON.stringify(outObj[t.esperadoCampo])}.`;
          }
        }
      }

      results.push({ nome: t.nome, ok, output, error: errorMsg });
    } catch (err) {
      results.push({
        nome: t.nome,
        ok: false,
        output: null,
        error: err instanceof Error ? err.message : String(err),
      });
    }
  }

  const passedCount = results.filter((r) => r.ok).length;
  const passed = testes.length > 0 && passedCount === testes.length;
  return {
    passed,
    results,
    summary: passed
      ? `Sandbox aprovada: ${passedCount}/${testes.length} testes passaram em isolamento.`
      : `Sandbox reprovou: ${passedCount}/${testes.length} testes passaram.`,
  };
}
