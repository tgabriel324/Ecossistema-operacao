/** Uso no servidor: npm run recuperar-acesso -- email@dominio [--tirar-segunda-etapa] */
import { gerarCodigoRecuperacao, idPorEmail } from "../server/auth.ts";
import { closeDb } from "../server/db.ts";
import { removerMfa } from "../server/mfa.ts";

const [email, ...resto] = process.argv.slice(2);
const id = email ? idPorEmail(email) : null;
if (!id) {
  console.error("Informe o e-mail de um usuário ativo.");
  process.exit(1);
}
if (resto.includes("--tirar-segunda-etapa")) removerMfa(id);
console.log(`Código (30 minutos, uso único): ${gerarCodigoRecuperacao(id, null)}`);
closeDb();
