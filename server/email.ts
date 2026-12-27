import nodemailer from "nodemailer";

export function emailLigado(): boolean {
  return ["SMTP_HOST", "SMTP_USER", "SMTP_PASS", "SMTP_FROM"].every((k) => Boolean(process.env[k]?.trim()));
}

/** Devolve true só quando o servidor de e-mail aceitou a mensagem. */
export async function enviarEmail(para: string, assunto: string, texto: string): Promise<boolean> {
  if (!emailLigado()) return false;
  const porta = Number(process.env.SMTP_PORT || 587);
  const transporte = nodemailer.createTransport({
    host: process.env.SMTP_HOST,
    port: porta,
    secure: porta === 465,
    requireTLS: porta !== 465,
    auth: { user: process.env.SMTP_USER, pass: process.env.SMTP_PASS },
    connectionTimeout: 10_000,
    socketTimeout: 15_000,
  });
  const r = await transporte.sendMail({ from: process.env.SMTP_FROM, to: para, subject: assunto, text: texto });
  return r.accepted.length > 0;
}
