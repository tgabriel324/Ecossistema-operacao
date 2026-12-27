import { spawn, type ChildProcess } from "node:child_process";
import crypto from "node:crypto";
import path from "node:path";
import { getDbPath, getEnvMode } from "./db.ts";

let desligar: (() => Promise<void>) | null = null;
export const desligarNucleoLocal = (): Promise<void> => desligar?.() ?? Promise.resolve();

/**
 * Liga o núcleo junto com o app, para subir tudo com um comando só.
 * Quem já roda o núcleo em outro lugar define NYROH_NUCLEO_URL e isto não faz nada.
 */
export async function ligarNucleoLocal(): Promise<boolean> {
  if (process.env.NYROH_NUCLEO_URL?.trim()) return true;
  const segredo = crypto.randomBytes(32).toString("hex");
  const python = process.env.NYROH_PYTHON?.trim() || (process.platform === "win32" ? "python" : "python3");
  const dados = process.env.NYROH_NUCLEO_DADOS?.trim() || path.join(path.dirname(getDbPath()), getEnvMode() === "production" ? "nucleo" : "nucleo-demo");
  let filho: ChildProcess | null = null;
  let saindo = false;
  let espera = 2_000;

  const subir = (): Promise<boolean> =>
    new Promise((resolve) => {
      const p = spawn(python, [path.resolve("services/nucleo/servidor.py")], {
        env: {
          ...process.env,
          NYROH_NUCLEO_SEGREDO: segredo,
          NYROH_NUCLEO_PORTA: "0",
          NYROH_NUCLEO_DADOS: dados,
          NYROH_NUCLEO_FILHO: "1",
          PYTHONIOENCODING: "utf-8",
          PYTHONDONTWRITEBYTECODE: "1",
        },
        stdio: ["pipe", "pipe", "inherit"],
        windowsHide: true,
      });
      filho = p;
      const prazo = setTimeout(() => resolve(false), 20_000);
      p.stdout!.setEncoding("utf8").on("data", (t: string) => {
        const porta = /na porta (\d+)/.exec(t)?.[1];
        if (!porta) return;
        process.env.NYROH_NUCLEO_URL = `http://127.0.0.1:${porta}`;
        process.env.NYROH_NUCLEO_SEGREDO = segredo;
        espera = 2_000;
        clearTimeout(prazo);
        resolve(true);
      });
      const caiu = () => {
        clearTimeout(prazo);
        resolve(false);
        if (filho !== p || saindo) return;
        filho = null;
        delete process.env.NYROH_NUCLEO_URL;
        console.error("O núcleo parou. Preço, fechamento e agentes ficam travados até ele voltar.");
        setTimeout(() => void subir(), espera).unref();
        espera = Math.min(espera * 2, 60_000);
      };
      p.on("error", caiu);
      p.on("exit", caiu);
    });

  desligar = () =>
    new Promise((resolve) => {
      saindo = true;
      delete process.env.NYROH_NUCLEO_URL;
      if (!filho || filho.exitCode !== null) return resolve();
      filho.once("exit", () => resolve());
      filho.stdin?.end();
    });
  process.on("exit", () => {
    saindo = true;
    filho?.kill();
  });
  for (const sinal of ["SIGINT", "SIGTERM"] as const) process.once(sinal, () => process.exit(0));
  return subir();
}
