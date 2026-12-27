/** Desenvolvimento: dados de exemplo, a menos que o ambiente diga outra coisa. */
process.env.NYROH_ENV ??= "demo";
const { iniciar } = await import("../server.ts");
await iniciar();
export {};
