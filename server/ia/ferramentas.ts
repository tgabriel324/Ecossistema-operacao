import { z } from "zod";
import type { ClientBrain, LeadItem } from "../../shared/types.ts";
import { pedirAprovacao } from "../aprovacoes.ts";
import { getDb, listClientBrains, listLeads, listNicheBrains, listTenants, runInTransaction } from "../db.ts";
import { resolverCerebro, type ValoresCerebro } from "../nucleo.ts";
import { listarRegrasDeNicho } from "../relatorio.ts";
import { lerManual } from "./cerebros.ts";
import type { Ferramenta } from "./provedores.ts";

export const CEREBRO = "atendimento-cliente-final";
/** Cliente e contato vêm sempre do servidor. A IA nunca escolhe em quem mexe. */
export interface Contexto {
  tenantId: string;
  leadId: string;
}

const texto = (descricao: string) => ({ type: "string", description: descricao });
export const VER_CONVERSA: Ferramenta = {
  nome: "ver_conversa",
  descricao: "Mostra a conversa e a situação do contato.",
  entrada: { type: "object", properties: {} },
};
export const LER_FICHA: Ferramenta = {
  nome: "ler_ficha",
  descricao: "Mostra a ficha da empresa: serviço, preço, horário, garantia, tom de voz e limites.",
  entrada: { type: "object", properties: {} },
};
export const LER_MANUAL: Ferramenta = {
  nome: "ler_manual",
  descricao: "Abre um manual de atendimento. Use só quando a situação pedir.",
  entrada: { type: "object", properties: { arquivo: { type: "string", enum: ["objecoes.md", "reclamacao.md"], description: "Qual manual abrir" } } },
};
export const REGISTRAR: Ferramenta = {
  nome: "registrar_contato",
  descricao: "Guarda o que a pessoa contou de novo sobre ela. Deixe vazio o que ela não disse: vazio não apaga o que já existe.",
  entrada: {
    type: "object",
    properties: {
      servico: texto("Serviço que a pessoa quer, nas palavras dela, ou vazio"),
      bairro: texto("Bairro ou cidade que ela disse, ou vazio"),
      resumo: texto("Resumo da conversa em uma frase, ou vazio"),
      proximoPasso: texto("O que falta acontecer agora, ou vazio"),
    },
  },
};
export const PEDIR_APROVACAO: Ferramenta = {
  nome: "pedir_aprovacao",
  descricao: "Pede o sim do dono da empresa para desconto ou resposta delicada. Só cria o pedido: nada é enviado nem prometido.",
  entrada: {
    type: "object",
    properties: {
      tipo: { type: "string", enum: ["desconto", "mensagem_sensivel"] },
      motivo: texto("Por que o dono precisa decidir, em uma frase"),
      textoExato: texto("O texto exato que seria enviado se ele disser sim"),
      valorCentavos: { type: "integer", description: "Valor do desconto em centavos. Zero quando não for desconto" },
    },
  },
};
export const PROPOR: Ferramenta = {
  nome: "propor_resposta",
  descricao: "Entrega a próxima mensagem para a equipe conferir. É sempre a última ferramenta. Não envia nada.",
  entrada: {
    type: "object",
    properties: {
      resposta: texto("Texto da mensagem, pronto para WhatsApp"),
      temperatura: { type: "string", enum: ["frio", "morno", "quente", "risco"], description: "quente: pronta para comprar. risco: reclamação ou ameaça" },
      intencao: { type: "string", enum: ["preco", "agendar", "duvida", "objecao", "reclamacao", "cancelamento", "saudacao", "outro"] },
      precisaHumano: { type: "boolean", description: "Verdadeiro quando uma pessoa da equipe precisa decidir ou assumir" },
      motivo: texto("Por que respondeu assim, em uma frase simples para a equipe"),
    },
  },
};
export const FERRAMENTAS_DA_CONVERSA = [LER_MANUAL, REGISTRAR, PEDIR_APROVACAO, PROPOR];

export const Proposta = z.object({
  resposta: z.string().trim().min(1).max(1500),
  temperatura: z.enum(["frio", "morno", "quente", "risco"]),
  intencao: z.enum(["preco", "agendar", "duvida", "objecao", "reclamacao", "cancelamento", "saudacao", "outro"]),
  precisaHumano: z.boolean(),
  motivo: z.string().trim().max(500),
});
export type Proposta = z.infer<typeof Proposta>;

export function buscarLead(leadId: string): LeadItem | undefined {
  const t = getDb().prepare("SELECT tenant_id FROM leads WHERE id = ?").get(leadId) as { tenant_id: string } | undefined;
  return t && listLeads(t.tenant_id).find((l) => l.id === leadId);
}

/** Regra da casa, depois nicho, depois cliente. Quem resolve é o núcleo. */
export async function montarFicha(tenantId: string): Promise<{ ficha: ValoresCerebro; marca: ClientBrain; nome: string }> {
  const tenant = listTenants(tenantId)[0];
  const b = listClientBrains(tenantId)[0];
  if (!tenant || !b) throw new Error("Este cliente ainda não tem ficha.");
  const nicho = listNicheBrains().find((n) => n.nicho === tenant.nicho);
  const preenchido = (o: Record<string, unknown>) =>
    Object.fromEntries(Object.entries(o).filter(([, v]) => (Array.isArray(v) ? v.length : v && !/^(a definir|a confirmar|não informad)/i.test(String(v)))));
  const ficha = await resolverCerebro({
    nicho_id: tenant.nicho,
    cliente_id: tenantId,
    mae: {
      tom_de_voz: "Claro, direto e educado",
      sempre_chamar_pessoa: ["desconto", "reembolso", "cancelamento", "reclamação", "ameaça de processo", "assunto de saúde"],
      nunca_prometer_em_nenhum_caso: ["resultado garantido", "prazo fora da ficha", "horário confirmado sem a equipe"],
    },
    nicho: preenchido({
      objecoes_comuns_do_nicho: nicho?.objecoesRecorrentes, sazonalidade: nicho?.sazonalidade,
      regras_aprendidas_no_nicho: listarRegrasDeNicho(tenant.nicho).filter((r) => r.estado === "aprovada").map((r) => r.regra),
    }),
    cliente: preenchido({
      empresa: tenant.nome, cidade: tenant.cidade, servicos: b.servicos, preco: b.faixaPreco, area_atendida: b.cidadesBairros, capacidade: b.capacidadeDiaria,
      horario: b.horarios, garantia: b.garantia, pagamento: b.formaPagamento, tom_de_voz: b.tomDeVoz, diferenciais: b.diferenciais, provas: b.provasAvaliacoes,
      objecoes_e_respostas: b.objecoesRespostas.map((o) => `${o.objecao}: ${o.resposta}`), perguntas_comuns: b.faqs.map((f) => `${f.pergunta} ${f.resposta}`),
      nunca_prometer: b.nuncaPrometer, exige_o_dono: b.exigeAprovacao, regras_comerciais: b.regrasComerciais,
    }),
  });
  // Preço da Nyroh é assunto da Nyroh: não entra na conversa do comprador do cliente.
  delete ficha.valores.oferta_centavos;
  delete ficha.valores.downsell_centavos;
  return { ficha, marca: b, nome: tenant.nome };
}

export const fichaEmTexto = (f: ValoresCerebro): string =>
  Object.entries(f.valores)
    .map(([k, { valor }]) => `${k.replace(/_/g, " ")}: ${Array.isArray(valor) ? valor.join("; ") : String(valor)}`)
    .join("\n");

/** As mesmas ferramentas servem para a IA do app e para quem entra pelo MCP. */
export async function executarFerramenta(nome: string, entrada: unknown, ctx: Contexto): Promise<unknown> {
  switch (nome) {
    case "ver_conversa": {
      const l = buscarLead(ctx.leadId);
      if (!l) throw new Error("Contato não encontrado.");
      return {
        nome: l.nome, origem: l.origem, situacao: l.status, servico: l.servicoInteresse, bairro: l.bairro, resumo: l.resumo, proximoPasso: l.proximoPasso,
        pediuParaSair: l.optOut, assumidoPorPessoa: l.assumidoPorHumano, mensagens: l.mensagens.slice(-40).map((m) => ({ de: m.autor, hora: m.hora, texto: m.texto })),
      };
    }
    case "ler_ficha":
      return (await montarFicha(ctx.tenantId)).ficha;
    case "ler_manual":
      return lerManual(CEREBRO, z.object({ arquivo: z.string() }).parse(entrada).arquivo);
    case "registrar_contato": {
      const e = z.object({ servico: z.string().max(120), bairro: z.string().max(80), resumo: z.string().max(300), proximoPasso: z.string().max(160) }).parse(entrada);
      getDb()
        .prepare(
          `UPDATE leads SET servico_interesse = COALESCE(NULLIF(?, ''), servico_interesse), bairro = COALESCE(NULLIF(?, ''), bairro),
            resumo = COALESCE(NULLIF(?, ''), resumo), proximo_passo = COALESCE(NULLIF(?, ''), proximo_passo) WHERE id = ? AND tenant_id = ?`
        )
        .run(e.servico.trim(), e.bairro.trim(), e.resumo.trim(), e.proximoPasso.trim(), ctx.leadId, ctx.tenantId);
      return { ok: true };
    }
    case "pedir_aprovacao": {
      const e = z
        .object({ tipo: z.enum(["desconto", "mensagem_sensivel"]), motivo: z.string().min(3).max(300), textoExato: z.string().min(1).max(1500), valorCentavos: z.number().int().min(0).max(100_000_000) })
        .parse(entrada);
      const l = buscarLead(ctx.leadId);
      const id = runInTransaction((db) =>
        pedirAprovacao(db, {
          tenantId: ctx.tenantId, escopo: "cliente", tipo: e.tipo, titulo: e.tipo === "desconto" ? `Dar desconto para ${l?.nome ?? "este contato"}?` : `Responder ${l?.nome ?? "este contato"} assim?`,
          detalhe: `Pedido do atendimento digital: ${e.motivo}`, previewExato: e.textoExato, canal: "WhatsApp",
          valorCentavos: e.tipo === "desconto" ? e.valorCentavos : null, recurso: `conversa:${ctx.leadId}`, recomendacao: "Confira a conversa antes de decidir.",
        })
      );
      return { pedido: id, situacao: "Aguardando o dono. Ainda não há autorização." };
    }
    default:
      throw new Error("Ferramenta desconhecida.");
  }
}
