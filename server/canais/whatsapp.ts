/** WhatsApp oficial (Cloud API da Meta). Nasce desligado: só envia com WHATSAPP_ENVIO=ligado e as chaves presentes. */
import { getEnvMode } from "../db.ts";

export type ResultadoEnvio = { estado: "enviada"; externalId: string } | { estado: "registrada" | "falhou"; motivo: string };

export function envioLigado(): boolean {
  return (
    getEnvMode() === "production" &&
    process.env.WHATSAPP_ENVIO === "ligado" &&
    Boolean(process.env.WHATSAPP_ACCESS_TOKEN?.trim())
  );
}

export async function enviarTexto(numeroRemetenteId: string | null, telefone: string | null, texto: string): Promise<ResultadoEnvio> {
  if (!envioLigado()) return { estado: "registrada", motivo: "O envio pelo WhatsApp ainda não está ligado." };
  if (!numeroRemetenteId) return { estado: "registrada", motivo: "Este cliente ainda não tem um número de WhatsApp ligado." };
  if (!telefone) return { estado: "registrada", motivo: "Este contato não tem telefone cadastrado." };
  const versao = process.env.META_API_VERSAO?.trim() || "v24.0";
  try {
    const r = await fetch(`https://graph.facebook.com/${versao}/${encodeURIComponent(numeroRemetenteId)}/messages`, {
      method: "POST",
      headers: { authorization: `Bearer ${process.env.WHATSAPP_ACCESS_TOKEN!.trim()}`, "content-type": "application/json" },
      body: JSON.stringify({ messaging_product: "whatsapp", recipient_type: "individual", to: telefone, type: "text", text: { body: texto } }),
      signal: AbortSignal.timeout(15_000),
    });
    const j = (await r.json().catch(() => ({}))) as { messages?: Array<{ id?: string }>; error?: { code?: number } };
    const externalId = j.messages?.[0]?.id;
    if (!r.ok || !externalId) return { estado: "falhou", motivo: `O WhatsApp recusou a mensagem (código ${j.error?.code ?? r.status}).` };
    return { estado: "enviada", externalId };
  } catch {
    // Sem resposta não dá para saber se saiu. Não repetimos sozinhos para não mandar em dobro.
    return { estado: "falhou", motivo: "O WhatsApp não respondeu. Confira a conversa antes de mandar de novo." };
  }
}
