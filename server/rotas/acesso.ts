import type { Express } from "express";
import QRCode from "qrcode";
import { z } from "zod";
import {
  claimInitialAdmin,
  concluirDesafio,
  consumePasswordResetToken,
  demoSwitchRole,
  encerrarSessoes,
  gerarCodigoRecuperacao,
  getAuthSession,
  getUserById,
  idPorEmail,
  loginWithEmail,
  requireAuth,
  requireCadastroMfa,
  signToken,
  type AuthedRequest,
} from "../auth.ts";
import { SENHA_MINIMA } from "../config.ts";
import { getEnvMode, logAudit } from "../db.ts";
import { emailLigado, enviarEmail } from "../email.ts";
import { confirmarMfa, iniciarMfa, removerMfa } from "../mfa.ts";
import { rateLimit } from "../security.ts";

export const senhaNova = z
  .string()
  .min(SENHA_MINIMA, `A senha precisa ter pelo menos ${SENHA_MINIMA} caracteres.`)
  .max(200);

export function rotasAcesso(app: Express): void {
  const limite = rateLimit({ keyPrefix: "auth", max: 25, windowMs: 60_000 });

  app.get("/api/auth/status", (req, res) => {
    res.json(getAuthSession(req));
  });

  app.post("/api/auth/setup", limite, (req, res) => {
    const p = z
      .object({
        email: z.string().email("E-mail inválido."),
        nome: z.string().min(2).max(120).optional().default("Thomas Gabriel"),
        password: senhaNova,
        setupCode: z.string().max(200).optional(),
      })
      .safeParse(req.body);
    if (!p.success) return void res.status(400).json({ error: p.error.issues[0]?.message || "Dados inválidos." });
    const r = claimInitialAdmin(p.data);
    if (!r.ok) return void res.status(409).json({ error: r.error });
    res.status(201).json(r);
  });

  app.post("/api/auth/login", limite, (req, res) => {
    const p = z.object({ email: z.string().email("Informe um e-mail válido."), password: z.string().min(1, "Informe a senha.").max(200) }).safeParse(req.body);
    if (!p.success) return void res.status(400).json({ error: p.error.issues[0]?.message || "Credenciais inválidas." });
    const r = loginWithEmail(p.data.email, p.data.password);
    if (!r.ok) return void res.status(r.bloqueado ? 429 : 401).json({ error: r.error });
    res.json(r);
  });

  app.post("/api/auth/mfa/entrar", limite, (req, res) => {
    const p = z.object({ desafio: z.string().min(10).max(2000), codigo: z.string().min(6).max(20) }).safeParse(req.body);
    if (!p.success) return void res.status(400).json({ error: "Digite o código de 6 números." });
    const r = concluirDesafio(p.data.desafio, p.data.codigo);
    if (!r.ok) return void res.status(r.bloqueado ? 429 : 401).json({ error: r.error });
    res.json(r);
  });

  app.post("/api/auth/mfa/iniciar", limite, requireCadastroMfa, async (req, res) => {
    const user = (req as AuthedRequest).authUser;
    try {
      const { segredo, uri } = iniciarMfa(user.id, user.email);
      res.json({ segredo, qr: await QRCode.toDataURL(uri, { margin: 1, width: 220 }) });
    } catch (e) {
      res.status(409).json({ error: e instanceof Error ? e.message : "Não foi possível iniciar." });
    }
  });

  app.post("/api/auth/mfa/confirmar", limite, requireCadastroMfa, (req, res) => {
    const user = (req as AuthedRequest).authUser;
    const p = z.object({ codigo: z.string().min(6).max(10) }).safeParse(req.body);
    const r = p.success ? confirmarMfa(user.id, p.data.codigo) : { ok: false as const, reservas: undefined };
    if (!r.ok) return void res.status(400).json({ error: "Código errado. Confira o relógio do celular e tente o próximo." });
    encerrarSessoes(user.id);
    logAudit({
      tenantId: user.tenantId, autorId: user.id, autorNome: user.nome, autorRole: user.role,
      acao: "mfa_ativado", entidade: "user", entidadeId: user.id, motivo: "Segunda etapa ativada pela própria pessoa.",
    });
    res.json({ ok: true, reservas: r.reservas, token: signToken(user, { mfa: true }) });
  });

  app.post("/api/auth/demo-switch", limite, (req, res) => {
    if (getEnvMode() !== "demo") return void res.status(403).json({ error: "Indisponível em produção." });
    const p = z.object({ email: z.string().email() }).safeParse(req.body);
    if (!p.success) return void res.status(400).json({ error: "E-mail inválido." });
    const r = demoSwitchRole(p.data.email);
    if (!r.ok) return void res.status(404).json({ error: r.error });
    res.json(r);
  });

  app.post("/api/auth/request-reset", limite, (req, res) => {
    const p = z.object({ email: z.string().email() }).safeParse(req.body);
    if (!p.success) return void res.status(400).json({ error: "Informe um e-mail válido." });
    const id = idPorEmail(p.data.email);
    if (getEnvMode() === "demo") {
      const resetToken = id ? gerarCodigoRecuperacao(id, null) : undefined;
      return void res.json({ ok: true, resetToken, message: "Modo demo: o código aparece aqui porque nenhum e-mail é enviado." });
    }
    if (!emailLigado()) {
      return void res.json({ ok: true, message: "O envio de e-mail ainda não está ligado. Peça um código de recuperação ao Thomas." });
    }
    // Resposta igual para e-mail que existe e que não existe; o envio segue em segundo plano.
    res.json({ ok: true, message: "Se este e-mail tiver acesso, o código chega em alguns minutos." });
    if (id) {
      const codigo = gerarCodigoRecuperacao(id, null);
      enviarEmail(p.data.email, "Código para trocar sua senha na Nyroh", `Seu código: ${codigo}\n\nEle vale por 30 minutos e só funciona uma vez.\nSe não foi você quem pediu, ignore esta mensagem.`)
        .catch((e: unknown) => console.error("Falha ao enviar e-mail de recuperação:", e instanceof Error ? e.message : e));
    }
  });

  app.post("/api/auth/confirm-reset", limite, (req, res) => {
    const p = z.object({ token: z.string().min(8).max(200), newPassword: senhaNova }).safeParse(req.body);
    if (!p.success) return void res.status(400).json({ error: p.error.issues[0]?.message || "Dados inválidos." });
    const r = consumePasswordResetToken(p.data.token, p.data.newPassword);
    if (!r.ok) return void res.status(400).json({ error: r.error });
    res.json({ ok: true, message: "Senha trocada. Entre com a nova." });
  });

  // Thomas gera o código e entrega à pessoa. Funciona sem e-mail.
  app.post("/api/users/:userId/codigo-recuperacao", limite, requireAuth, (req, res) => {
    const user = (req as AuthedRequest).authUser;
    if (user.role !== "thomas") return void res.status(403).json({ error: "Só o Thomas gera código de recuperação." });
    const alvo = getUserById(String(req.params.userId));
    if (!alvo) return void res.status(404).json({ error: "Usuário não encontrado ou desativado." });
    const p = z.object({ tirarSegundaEtapa: z.boolean().optional() }).safeParse(req.body ?? {});
    if (p.success && p.data.tirarSegundaEtapa) {
      removerMfa(alvo.id);
      encerrarSessoes(alvo.id);
      logAudit({
        tenantId: alvo.tenantId, autorId: user.id, autorNome: user.nome, autorRole: user.role,
        acao: "mfa_removido", entidade: "user", entidadeId: alvo.id, motivo: "Pessoa perdeu o celular; precisa cadastrar de novo.",
      });
    }
    res.json({ ok: true, codigo: gerarCodigoRecuperacao(alvo.id, user), validadeMin: 30 });
  });
}
