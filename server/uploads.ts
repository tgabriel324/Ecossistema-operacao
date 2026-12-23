import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";

export const MAX_UPLOAD_BYTES = 4 * 1024 * 1024; // 4 MB

const ALLOWED_MIME_TO_EXT: Record<string, string> = {
  "image/png": ".png",
  "image/jpeg": ".jpg",
  "image/webp": ".webp",
  "application/pdf": ".pdf",
  "text/plain": ".txt",
};

export function getUploadsBaseDir(): string {
  return path.resolve(process.cwd(), "data", "uploads");
}

function sanitizeTenantDir(tenantId: string): string {
  const safe = tenantId.replace(/[^a-zA-Z0-9_-]/g, "");
  if (!safe || safe !== tenantId) {
    throw new Error("Identificador de empresa inválido para armazenamento.");
  }
  return safe;
}

function matchesMagicBytes(buf: Buffer, mimeType: string): boolean {
  if (mimeType === "image/png") {
    return (
      buf.length >= 8 &&
      buf[0] === 0x89 &&
      buf[1] === 0x50 &&
      buf[2] === 0x4e &&
      buf[3] === 0x47 &&
      buf[4] === 0x0d &&
      buf[5] === 0x0a &&
      buf[6] === 0x1a &&
      buf[7] === 0x0a
    );
  }
  if (mimeType === "image/jpeg") {
    return buf.length >= 3 && buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff;
  }
  if (mimeType === "image/webp") {
    return (
      buf.length >= 12 &&
      buf.subarray(0, 4).toString("ascii") === "RIFF" &&
      buf.subarray(8, 12).toString("ascii") === "WEBP"
    );
  }
  if (mimeType === "application/pdf") {
    return buf.length >= 5 && buf.subarray(0, 5).toString("ascii") === "%PDF-";
  }
  if (mimeType === "text/plain") {
    // Reject obvious binary control chars (NUL bytes)
    return !buf.includes(0x00);
  }
  return false;
}

export function formatBytesLabel(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export function saveValidatedUpload(params: {
  tenantId: string;
  fileName: string;
  mimeType: string;
  base64Data: string;
}): {
  storedName: string;
  originalName: string;
  mimeType: string;
  bytesSize: number;
  tamanhoLabel: string;
} {
  const safeTenant = sanitizeTenantDir(params.tenantId);
  const mime = params.mimeType.trim().toLowerCase();
  const ext = ALLOWED_MIME_TO_EXT[mime];
  if (!ext) {
    throw new Error("Tipo de arquivo não permitido. Envie PNG, JPG, WEBP, PDF ou TXT.");
  }

  // Strip optional data URI prefix if sent by FileReader
  const rawBase64 = params.base64Data.includes(",")
    ? params.base64Data.split(",").pop() || ""
    : params.base64Data;
  const cleaned = rawBase64.replace(/\s+/g, "");
  if (!cleaned || !/^[A-Za-z0-9+/=]+$/.test(cleaned)) {
    throw new Error("Conteúdo do arquivo inválido (base64 malformado).");
  }

  const buffer = Buffer.from(cleaned, "base64");
  if (buffer.length === 0) {
    throw new Error("Arquivo vazio não é permitido.");
  }
  if (buffer.length > MAX_UPLOAD_BYTES) {
    throw new Error("Arquivo excede o limite máximo de 4 MB.");
  }
  if (!matchesMagicBytes(buffer, mime)) {
    throw new Error("Assinatura do arquivo não confere com o tipo informado.");
  }

  const cleanOrig = path.basename(params.fileName || `arquivo${ext}`).replace(/[^\w.\- ]/g, "_").slice(0, 120);
  const storedName = `${crypto.randomUUID()}${ext}`;
  const baseDir = getUploadsBaseDir();
  const tenantDir = path.resolve(baseDir, safeTenant);
  if (!tenantDir.startsWith(baseDir + path.sep)) {
    throw new Error("Caminho de destino inválido.");
  }
  fs.mkdirSync(tenantDir, { recursive: true });
  const targetPath = path.resolve(tenantDir, storedName);
  if (!targetPath.startsWith(tenantDir + path.sep)) {
    throw new Error("Caminho de arquivo inválido.");
  }

  fs.writeFileSync(targetPath, buffer);
  return {
    storedName,
    originalName: cleanOrig,
    mimeType: mime,
    bytesSize: buffer.length,
    tamanhoLabel: formatBytesLabel(buffer.length),
  };
}

export function resolveUploadPath(tenantId: string, storedName: string): string | null {
  const safeTenant = sanitizeTenantDir(tenantId);
  const safeName = path.basename(storedName);
  if (!safeName || safeName !== storedName) return null;
  const baseDir = getUploadsBaseDir();
  const tenantDir = path.resolve(baseDir, safeTenant);
  if (!tenantDir.startsWith(baseDir + path.sep)) return null;
  const fullPath = path.resolve(tenantDir, safeName);
  if (!fullPath.startsWith(tenantDir + path.sep)) return null;
  return fs.existsSync(fullPath) ? fullPath : null;
}

export function removeUploadIfExists(tenantId: string, storedName: string | null): void {
  if (!storedName) return;
  try {
    const resolved = resolveUploadPath(tenantId, storedName);
    if (resolved) fs.unlinkSync(resolved);
  } catch {
    // ignore cleanup failure
  }
}
