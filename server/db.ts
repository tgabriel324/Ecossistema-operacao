import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { DatabaseSync, backup as sqliteBackup } from "node:sqlite";
import type {
  AgentItem,
  ApprovalItem,
  AuditLogItem,
  CampaignItem,
  ClientBrain,
  ContentAsset,
  Contract,
  CostLedgerEntry,
  DiagnosisRecord,
  FileItem,
  LeadItem,
  LossItem,
  MarginReport,
  MasterChecklistItem,
  NicheBrain,
  NotificationItem,
  Organization,
  PaymentRecord,
  QueueJob,
  QuoteItem,
  ReviewItem,
  RoleId,
  SaleItem,
  ScriptItem,
  SitePageItem,
  SugestaoIa,
  SupportTicket,
  Tenant,
  UserAccount,
  VariableChange,
  WebhookEvent,
  WorkOrderItem,
} from "../shared/types.ts";
import { ROLE_PERMISSIONS } from "./security.ts";
import { runCalculadoraMargem } from "./scripts-pool.ts";

export function getEnvMode(): "demo" | "production" {
  // Falha fechada: demonstração só existe quando pedida de propósito.
  return process.env.NYROH_ENV === "demo" ? "demo" : "production";
}

const DATA_DIR = path.resolve(process.cwd(), "data");
export function getDbPath(): string {
  if (process.env.NYROH_DB_PATH?.trim()) {
    return path.resolve(process.cwd(), process.env.NYROH_DB_PATH.trim());
  }
  return path.join(DATA_DIR, getEnvMode() === "production" ? "nyroh-prod.db" : "nyroh-demo.db");
}

export function getBackupDir(): string {
  return path.join(DATA_DIR, "backups");
}

let dbInstance: DatabaseSync | null = null;
let currentDbPath: string | null = null;

function nowIso(): string {
  return new Date().toISOString();
}

function hoursAgoIso(hours: number): string {
  return new Date(Date.now() - hours * 3600 * 1000).toISOString();
}

function daysFromNowIso(days: number): string {
  return new Date(Date.now() + days * 24 * 3600 * 1000).toISOString();
}

export function hashPasswordSync(password: string): string {
  const salt = crypto.randomBytes(16).toString("hex");
  const derived = crypto.scryptSync(password, salt, 64).toString("hex");
  return `${salt}:${derived}`;
}

export function getDb(): DatabaseSync {
  const targetPath = getDbPath();
  if (dbInstance && currentDbPath === targetPath) {
    return dbInstance;
  }
  if (dbInstance) {
    try {
      dbInstance.close();
    } catch {
      // ignore close errors during switch
    }
  }
  fs.mkdirSync(path.dirname(targetPath), { recursive: true });
  const db = new DatabaseSync(targetPath);
  db.exec("PRAGMA journal_mode = WAL;");
  db.exec("PRAGMA foreign_keys = ON;");
  // A instância vale antes da semente: logAudit usa getDb() e abriria outra conexão.
  dbInstance = db;
  currentDbPath = targetPath;
  try {
    db.exec("PRAGMA busy_timeout = 5000;");
    runMigrations(db);
    seedIfNeeded(db);
  } catch (err) {
    closeDb();
    throw err;
  }
  return db;
}

export function closeDb(): void {
  if (dbInstance) {
    dbInstance.close();
    dbInstance = null;
    currentDbPath = null;
  }
}

export function runInTransaction<T>(fn: (db: DatabaseSync) => T): T {
  const db = getDb();
  db.exec("BEGIN IMMEDIATE;");
  try {
    const result = fn(db);
    db.exec("COMMIT;");
    return result;
  } catch (err) {
    db.exec("ROLLBACK;");
    throw err;
  }
}

function runMigrations(db: DatabaseSync): void {
  db.exec(`
    CREATE TABLE IF NOT EXISTS schema_migrations (
      version INTEGER PRIMARY KEY,
      name TEXT NOT NULL,
      applied_at TEXT NOT NULL
    );
  `);

  const applied = new Set<number>(
    (db.prepare("SELECT version FROM schema_migrations").all() as Array<{ version: number }>).map((r) => r.version)
  );

  if (!applied.has(1)) {
    db.exec(`
      CREATE TABLE IF NOT EXISTS organizations (
        id TEXT PRIMARY KEY,
        nome TEXT NOT NULL,
        modo TEXT NOT NULL,
        plano_entrada_brl REAL NOT NULL,
        downsell_brl REAL NOT NULL,
        criado_em TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS tenants (
        id TEXT PRIMARY KEY,
        organization_id TEXT NOT NULL,
        nome TEXT NOT NULL,
        marca TEXT NOT NULL,
        nicho TEXT NOT NULL,
        cidade TEXT NOT NULL,
        status TEXT NOT NULL,
        plano TEXT NOT NULL,
        mensalidade_brl REAL NOT NULL,
        verba_anuncio_brl REAL NOT NULL,
        infra_brl REAL NOT NULL,
        horas_humanas_mes REAL NOT NULL,
        custo_hora_humana_brl REAL NOT NULL,
        saude_conta TEXT NOT NULL,
        risco_cancelamento INTEGER NOT NULL DEFAULT 0,
        motivo_risco TEXT,
        upgrade_potencial TEXT,
        origem TEXT NOT NULL,
        imagem_slot TEXT NOT NULL,
        site_url TEXT NOT NULL,
        whatsapp_display TEXT NOT NULL,
        etapa_onboarding INTEGER NOT NULL DEFAULT 1,
        criado_em TEXT NOT NULL,
        FOREIGN KEY (organization_id) REFERENCES organizations(id)
      );

      CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        email TEXT UNIQUE NOT NULL,
        nome TEXT NOT NULL,
        role TEXT NOT NULL,
        tenant_id TEXT,
        password_hash TEXT NOT NULL,
        ativo INTEGER NOT NULL DEFAULT 1,
        criado_em TEXT NOT NULL,
        ultimo_login_em TEXT,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS role_permissions (
        role TEXT NOT NULL,
        permission TEXT NOT NULL,
        PRIMARY KEY (role, permission)
      );

      CREATE TABLE IF NOT EXISTS password_reset_tokens (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        token_hash TEXT NOT NULL,
        expires_at TEXT NOT NULL,
        used INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY (user_id) REFERENCES users(id)
      );

      CREATE TABLE IF NOT EXISTS contracts (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        plano TEXT NOT NULL,
        valor_mensal_brl REAL NOT NULL,
        fidelidade INTEGER NOT NULL DEFAULT 0,
        verba_separada INTEGER NOT NULL DEFAULT 1,
        status TEXT NOT NULL,
        inicio_em TEXT NOT NULL,
        proximo_vencimento_em TEXT NOT NULL,
        observacoes TEXT NOT NULL,
        origem TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS payments (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        contract_id TEXT NOT NULL,
        competencia TEXT NOT NULL,
        valor_brl REAL NOT NULL,
        metodo TEXT NOT NULL,
        status TEXT NOT NULL,
        vencimento_em TEXT NOT NULL,
        pago_em TEXT,
        referencia_externa TEXT,
        origem TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (contract_id) REFERENCES contracts(id)
      );

      CREATE TABLE IF NOT EXISTS client_brains (
        tenant_id TEXT PRIMARY KEY,
        versao INTEGER NOT NULL,
        atualizado_em TEXT NOT NULL,
        payload_json TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS niche_brains (
        nicho TEXT PRIMARY KEY,
        payload_json TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS integrations (
        id TEXT PRIMARY KEY,
        tenant_id TEXT,
        escopo TEXT NOT NULL,
        provider TEXT NOT NULL,
        nome TEXT NOT NULL,
        status TEXT NOT NULL,
        conta_conectada TEXT,
        permissao TEXT NOT NULL,
        ultima_sync_em TEXT,
        ultimo_erro TEXT,
        proximo_passo TEXT NOT NULL,
        dono_bloqueio TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS leads (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        nome TEXT NOT NULL,
        origem TEXT NOT NULL,
        bairro TEXT NOT NULL,
        servico_interesse TEXT NOT NULL,
        status TEXT NOT NULL,
        qualificado INTEGER NOT NULL DEFAULT 0,
        primeira_resposta_min REAL NOT NULL,
        ultima_msg_cliente_em TEXT NOT NULL,
        resumo TEXT NOT NULL,
        proximo_passo TEXT NOT NULL,
        responsavel TEXT NOT NULL,
        valor_estimado_brl REAL NOT NULL,
        assumido_por_humano INTEGER NOT NULL DEFAULT 0,
        origem_dado TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS messages (
        id TEXT PRIMARY KEY,
        lead_id TEXT NOT NULL,
        tenant_id TEXT NOT NULL,
        autor TEXT NOT NULL,
        texto TEXT NOT NULL,
        hora TEXT NOT NULL,
        external_id TEXT UNIQUE,
        criado_em TEXT NOT NULL,
        FOREIGN KEY (lead_id) REFERENCES leads(id),
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS quotes (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        lead_id TEXT NOT NULL,
        valor_brl REAL NOT NULL,
        descricao TEXT NOT NULL,
        status TEXT NOT NULL,
        criado_em TEXT NOT NULL,
        origem TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (lead_id) REFERENCES leads(id)
      );

      CREATE TABLE IF NOT EXISTS sales (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        lead_id TEXT NOT NULL,
        quote_id TEXT,
        valor_fechado_brl REAL NOT NULL,
        origem_atribuida TEXT NOT NULL,
        fechado_em TEXT NOT NULL,
        origem TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (lead_id) REFERENCES leads(id)
      );

      CREATE TABLE IF NOT EXISTS losses (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        lead_id TEXT NOT NULL,
        motivo TEXT NOT NULL,
        detalhe TEXT NOT NULL,
        valor_perdido_brl REAL NOT NULL,
        criado_em TEXT NOT NULL,
        origem TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
        FOREIGN KEY (lead_id) REFERENCES leads(id)
      );

      CREATE TABLE IF NOT EXISTS work_orders (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        lead_id TEXT,
        titulo TEXT NOT NULL,
        status TEXT NOT NULL,
        responsavel TEXT NOT NULL,
        prazo TEXT NOT NULL,
        criado_em TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS queue_jobs (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        dedup_key TEXT UNIQUE NOT NULL,
        tipo TEXT NOT NULL,
        frente TEXT NOT NULL,
        agente_id TEXT NOT NULL,
        titulo TEXT NOT NULL,
        dono TEXT NOT NULL,
        prazo TEXT NOT NULL,
        fogo INTEGER NOT NULL DEFAULT 0,
        bloqueio TEXT,
        prova TEXT,
        proximo_passo TEXT NOT NULL,
        escalonamento TEXT NOT NULL,
        tentativas INTEGER NOT NULL DEFAULT 1,
        max_tentativas INTEGER NOT NULL DEFAULT 3,
        status TEXT NOT NULL,
        criado_em TEXT NOT NULL,
        atualizado_em TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS agents (
        id TEXT PRIMARY KEY,
        nome TEXT NOT NULL,
        grupo TEXT NOT NULL,
        funcao TEXT NOT NULL,
        limite TEXT NOT NULL,
        script_id TEXT,
        status TEXT NOT NULL,
        ultima_execucao_em TEXT,
        ultima_prova TEXT,
        ultimo_erro TEXT,
        custo_acumulado_brl REAL NOT NULL DEFAULT 0,
        execucoes INTEGER NOT NULL DEFAULT 0
      );

      CREATE TABLE IF NOT EXISTS scripts (
        id TEXT PRIMARY KEY,
        nome TEXT NOT NULL,
        frente TEXT NOT NULL,
        descricao TEXT NOT NULL,
        versao INTEGER NOT NULL,
        versoes_anteriores_json TEXT NOT NULL,
        codigo TEXT NOT NULL,
        execucoes INTEGER NOT NULL DEFAULT 0,
        economia_por_execucao_brl REAL NOT NULL,
        custo_por_execucao_brl REAL NOT NULL,
        origem TEXT NOT NULL,
        status TEXT NOT NULL,
        autor_id TEXT NOT NULL,
        aprovado_por_id TEXT,
        ultima_execucao_em TEXT,
        ultimo_resultado TEXT,
        testes_json TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS content_assets (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        frente TEXT NOT NULL,
        tipo TEXT NOT NULL,
        titulo TEXT NOT NULL,
        resumo TEXT NOT NULL,
        conteudo TEXT NOT NULL,
        status TEXT NOT NULL,
        comentario_cliente TEXT,
        qa_resultado_json TEXT,
        criado_em TEXT NOT NULL,
        origem TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS campaigns (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        canal TEXT NOT NULL,
        nome TEXT NOT NULL,
        status TEXT NOT NULL,
        orcamento_diario_brl REAL NOT NULL,
        gasto_total_brl REAL NOT NULL,
        receita_brl REAL NOT NULL,
        conversas_qualificadas INTEGER NOT NULL,
        vendas INTEGER NOT NULL,
        cpc_brl REAL NOT NULL,
        frequencia REAL NOT NULL,
        pixel_ok INTEGER NOT NULL DEFAULT 1,
        criativo_principal TEXT NOT NULL,
        diagnostico TEXT NOT NULL,
        origem TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS site_pages (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        slug TEXT NOT NULL,
        titulo TEXT NOT NULL,
        url TEXT NOT NULL,
        ssl_ok INTEGER NOT NULL DEFAULT 0,
        seo_ok INTEGER NOT NULL DEFAULT 0,
        geo_schema_ok INTEGER NOT NULL DEFAULT 0,
        ultima_checagem_em TEXT,
        status TEXT NOT NULL,
        origem TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS reviews (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        cliente_nome TEXT NOT NULL,
        nota INTEGER,
        comentario TEXT NOT NULL,
        status TEXT NOT NULL,
        criado_em TEXT NOT NULL,
        origem TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS approvals (
        id TEXT PRIMARY KEY,
        numero INTEGER NOT NULL,
        tenant_id TEXT NOT NULL,
        escopo TEXT NOT NULL,
        tipo TEXT NOT NULL,
        titulo TEXT NOT NULL,
        detalhe TEXT NOT NULL,
        preview_exato TEXT NOT NULL,
        canal TEXT NOT NULL,
        valor_brl REAL,
        recomendacao TEXT NOT NULL,
        status TEXT NOT NULL,
        comentario TEXT,
        decidido_por TEXT,
        decidido_em TEXT,
        criado_em TEXT NOT NULL,
        origem TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS files (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        categoria TEXT NOT NULL,
        titulo TEXT NOT NULL,
        resumo TEXT NOT NULL,
        tamanho_label TEXT NOT NULL,
        criado_em TEXT NOT NULL,
        origem TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS audit_logs (
        id TEXT PRIMARY KEY,
        tenant_id TEXT,
        autor_id TEXT NOT NULL,
        autor_nome TEXT NOT NULL,
        autor_role TEXT NOT NULL,
        acao TEXT NOT NULL,
        entidade TEXT NOT NULL,
        entidade_id TEXT NOT NULL,
        antes_json TEXT,
        depois_json TEXT,
        motivo TEXT NOT NULL,
        origem TEXT NOT NULL,
        criado_em TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS cost_ledger (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        tipo TEXT NOT NULL,
        acao TEXT NOT NULL,
        custo_brl REAL NOT NULL,
        tokens INTEGER NOT NULL DEFAULT 0,
        horas REAL NOT NULL DEFAULT 0,
        criado_em TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS support_tickets (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        titulo TEXT NOT NULL,
        descricao TEXT NOT NULL,
        prioridade TEXT NOT NULL,
        status TEXT NOT NULL,
        responsavel_atual TEXT NOT NULL,
        aberto_por TEXT NOT NULL,
        criado_em TEXT NOT NULL,
        atualizado_em TEXT NOT NULL,
        mensagens_json TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS notifications (
        id TEXT PRIMARY KEY,
        tenant_id TEXT,
        para_role TEXT NOT NULL,
        titulo TEXT NOT NULL,
        texto TEXT NOT NULL,
        lida INTEGER NOT NULL DEFAULT 0,
        criado_em TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS variables_history (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        chave TEXT NOT NULL,
        camada TEXT NOT NULL,
        valor_anterior TEXT NOT NULL,
        valor_novo TEXT NOT NULL,
        versao INTEGER NOT NULL,
        autor TEXT NOT NULL,
        motivo TEXT NOT NULL,
        criado_em TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS diagnoses (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        url TEXT NOT NULL,
        criado_em TEXT NOT NULL,
        checks_json TEXT NOT NULL,
        analise_ia TEXT,
        roadmap_json TEXT NOT NULL,
        origem TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );

      CREATE TABLE IF NOT EXISTS webhook_events (
        id TEXT PRIMARY KEY,
        provider TEXT NOT NULL,
        external_event_id TEXT UNIQUE NOT NULL,
        tenant_id TEXT,
        status TEXT NOT NULL,
        tentativas INTEGER NOT NULL DEFAULT 1,
        resumo TEXT NOT NULL,
        erro TEXT,
        recebido_em TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS master_checklist (
        id TEXT PRIMARY KEY,
        categoria TEXT NOT NULL,
        item TEXT NOT NULL,
        status TEXT NOT NULL,
        evidencia TEXT NOT NULL,
        dono_bloqueio TEXT,
        atualizado_em TEXT NOT NULL
      );

      CREATE INDEX IF NOT EXISTS idx_leads_tenant ON leads(tenant_id);
      CREATE INDEX IF NOT EXISTS idx_messages_lead ON messages(lead_id);
      CREATE INDEX IF NOT EXISTS idx_approvals_tenant ON approvals(tenant_id);
      CREATE INDEX IF NOT EXISTS idx_audit_tenant ON audit_logs(tenant_id);
      CREATE INDEX IF NOT EXISTS idx_cost_tenant ON cost_ledger(tenant_id);
      CREATE INDEX IF NOT EXISTS idx_campaigns_tenant ON campaigns(tenant_id);
      CREATE INDEX IF NOT EXISTS idx_assets_tenant ON content_assets(tenant_id);
    `);
    db.prepare("INSERT INTO schema_migrations (version, name, applied_at) VALUES (?, ?, ?)").run(
      1,
      "initial_nyroh_os_30_entities",
      nowIso()
    );
  }

  if (!applied.has(2)) {
    const fileCols = new Set<string>(
      (db.prepare("PRAGMA table_info(files)").all() as Array<{ name: string }>).map((c) => c.name)
    );
    if (!fileCols.has("stored_name")) db.exec("ALTER TABLE files ADD COLUMN stored_name TEXT;");
    if (!fileCols.has("mime_type")) db.exec("ALTER TABLE files ADD COLUMN mime_type TEXT;");
    if (!fileCols.has("bytes_size")) db.exec("ALTER TABLE files ADD COLUMN bytes_size INTEGER;");
    if (!fileCols.has("original_name")) db.exec("ALTER TABLE files ADD COLUMN original_name TEXT;");
    if (!fileCols.has("uploaded_by")) db.exec("ALTER TABLE files ADD COLUMN uploaded_by TEXT;");
    db.prepare("INSERT INTO schema_migrations (version, name, applied_at) VALUES (?, ?, ?)").run(
      2,
      "files_real_upload_metadata",
      nowIso()
    );
  }

  if (!applied.has(3)) migracao3(db);
  if (!applied.has(4)) migracao4(db);
}

/** Gasto lido dos anúncios e regra de nicho com prova. */
function migracao4(db: DatabaseSync): void {
  db.exec("BEGIN IMMEDIATE;");
  try {
    db.exec(`
      CREATE TABLE IF NOT EXISTS gasto_anuncio (
        tenant_id TEXT NOT NULL,
        canal TEXT NOT NULL,
        anuncio_id TEXT NOT NULL,
        competencia TEXT NOT NULL,
        nome TEXT NOT NULL,
        gasto_brl REAL NOT NULL,
        atualizado_em TEXT NOT NULL,
        PRIMARY KEY (tenant_id, canal, anuncio_id, competencia),
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );
      CREATE TABLE IF NOT EXISTS regras_nicho (
        id TEXT PRIMARY KEY,
        nicho TEXT NOT NULL,
        tipo TEXT NOT NULL,
        motivo TEXT NOT NULL,
        prova TEXT NOT NULL,
        regra TEXT,
        estado TEXT NOT NULL,
        decidido_por TEXT,
        criado_em TEXT NOT NULL,
        UNIQUE (nicho, tipo, motivo)
      );
    `);
    db.prepare("INSERT INTO schema_migrations (version, name, applied_at) VALUES (?, ?, ?)").run(4, "anuncios_e_regras_de_nicho", nowIso());
    db.exec("COMMIT;");
  } catch (err) {
    db.exec("ROLLBACK;");
    throw err;
  }
}

function colunas(db: DatabaseSync, tabela: string): Set<string> {
  return new Set((db.prepare(`PRAGMA table_info(${tabela})`).all() as Array<{ name: string }>).map((c) => c.name));
}

function garantirColunas(db: DatabaseSync, tabela: string, defs: Array<[string, string]>): void {
  const atuais = colunas(db, tabela);
  for (const [nome, tipo] of defs) {
    if (!atuais.has(nome)) db.exec(`ALTER TABLE ${tabela} ADD COLUMN ${nome} ${tipo};`);
  }
}

/** Corpo e cérebro: lead por telefone, evento bruto, aprovação de uso único, MFA, IA e fila de saída. */
function migracao3(db: DatabaseSync): void {
  db.exec("BEGIN IMMEDIATE;");
  try {
    garantirColunas(db, "leads", [["telefone", "TEXT"], ["opt_out", "INTEGER NOT NULL DEFAULT 0"], ["criado_em", "TEXT"]]);
    garantirColunas(db, "sales", [["motivo", "TEXT"]]);
    // 'registrada' = está só aqui; 'enviada' = o WhatsApp confirmou
    garantirColunas(db, "messages", [["envio", "TEXT NOT NULL DEFAULT 'registrada'"]]);
    db.exec("UPDATE messages SET envio = 'recebida' WHERE autor = 'cliente'");
    garantirColunas(db, "users", [
      ["sessao_versao", "INTEGER NOT NULL DEFAULT 0"],
      ["falhas_login", "INTEGER NOT NULL DEFAULT 0"],
      ["bloqueado_ate", "TEXT"],
    ]);
    garantirColunas(db, "approvals", [
      ["valor_centavos", "INTEGER"],
      ["recurso", "TEXT"],
      ["expira_em", "TEXT"],
      ["consumida_em", "TEXT"],
      ["consumida_ref", "TEXT"],
      ["nucleo_id", "TEXT"],
    ]);
    garantirColunas(db, "webhook_events", [
      ["corpo_json", "TEXT"],
      ["corpo_sha256", "TEXT"],
      ["proxima_tentativa_em", "TEXT"],
      ["processado_em", "TEXT"],
    ]);
    garantirColunas(db, "contracts", [["cobranca", "TEXT NOT NULL DEFAULT 'mensal'"], ["valor_unico_brl", "REAL NOT NULL DEFAULT 0"]]);
    garantirColunas(db, "tenants", [
      ["ia_limite_brl_mes", "REAL NOT NULL DEFAULT 30"],
      ["ia_autonomia", "TEXT NOT NULL DEFAULT 'sugerir'"],
    ]);
    garantirColunas(db, "audit_logs", [["hash_anterior", "TEXT"], ["hash", "TEXT"]]);
    db.exec(`
      CREATE UNIQUE INDEX IF NOT EXISTS idx_leads_tenant_telefone ON leads(tenant_id, telefone) WHERE telefone IS NOT NULL;
      CREATE TABLE IF NOT EXISTS user_mfa (
        user_id TEXT PRIMARY KEY,
        segredo_cifrado TEXT NOT NULL,
        ativo INTEGER NOT NULL DEFAULT 0,
        ultimo_passo INTEGER NOT NULL DEFAULT 0,
        reservas_json TEXT NOT NULL DEFAULT '[]',
        criado_em TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(id)
      );
      CREATE TABLE IF NOT EXISTS canais_tenant (
        provider TEXT NOT NULL,
        conta_externa TEXT NOT NULL,
        tenant_id TEXT NOT NULL,
        criado_em TEXT NOT NULL,
        PRIMARY KEY (provider, conta_externa),
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );
      CREATE TABLE IF NOT EXISTS eventos_saida (
        id TEXT PRIMARY KEY,
        tipo TEXT NOT NULL,
        tenant_id TEXT,
        payload_json TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'pendente',
        tentativas INTEGER NOT NULL DEFAULT 0,
        proxima_tentativa_em TEXT NOT NULL,
        resultado_json TEXT,
        erro TEXT,
        criado_em TEXT NOT NULL
      );
      CREATE TABLE IF NOT EXISTS ia_decisoes (
        id TEXT PRIMARY KEY,
        tenant_id TEXT NOT NULL,
        lead_id TEXT,
        origem TEXT NOT NULL,
        provedor TEXT NOT NULL,
        modelo TEXT NOT NULL,
        cerebros_json TEXT NOT NULL,
        proposta_json TEXT NOT NULL,
        estado TEXT NOT NULL,
        motivo TEXT,
        tokens_entrada INTEGER NOT NULL DEFAULT 0,
        tokens_saida INTEGER NOT NULL DEFAULT 0,
        custo_brl REAL,
        decidido_por TEXT,
        criado_em TEXT NOT NULL,
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );
      CREATE TABLE IF NOT EXISTS relatorios_mensais (
        tenant_id TEXT NOT NULL,
        competencia TEXT NOT NULL,
        payload_json TEXT NOT NULL,
        criado_em TEXT NOT NULL,
        PRIMARY KEY (tenant_id, competencia),
        FOREIGN KEY (tenant_id) REFERENCES tenants(id)
      );
      CREATE INDEX IF NOT EXISTS idx_ia_tenant ON ia_decisoes(tenant_id, criado_em);
      CREATE INDEX IF NOT EXISTS idx_saida_status ON eventos_saida(status, proxima_tentativa_em);
      -- R$ 380 é pagamento único, nunca mensalidade
      UPDATE contracts SET cobranca = 'unico', valor_unico_brl = valor_mensal_brl, valor_mensal_brl = 0
        WHERE plano = 'downsell_380' AND cobranca = 'mensal';
      UPDATE tenants SET mensalidade_brl = 0 WHERE plano = 'downsell_380';
      -- números que vieram da semente antiga nunca foram execuções reais
      UPDATE agents SET execucoes = 0, ultima_prova = NULL, ultima_execucao_em = NULL, custo_acumulado_brl = 0;
      -- trilha de auditoria: só acrescenta
      CREATE TRIGGER IF NOT EXISTS audit_sem_update BEFORE UPDATE ON audit_logs
        BEGIN SELECT RAISE(ABORT, 'auditoria nao pode ser alterada'); END;
      CREATE TRIGGER IF NOT EXISTS audit_sem_delete BEFORE DELETE ON audit_logs
        BEGIN SELECT RAISE(ABORT, 'auditoria nao pode ser apagada'); END;
    `);
    db.prepare("INSERT INTO schema_migrations (version, name, applied_at) VALUES (?, ?, ?)").run(3, "corpo_e_cerebro", nowIso());
    db.exec("COMMIT;");
  } catch (err) {
    db.exec("ROLLBACK;");
    throw err;
  }
}

function hashAuditoria(campos: unknown[]): string {
  return crypto.createHash("sha256").update(JSON.stringify(campos)).digest("hex");
}

/** Confere a corrente da auditoria. Devolve o id do primeiro registro adulterado, ou null. */
export function conferirAuditoria(): { registros: number; quebradoEm: string | null } {
  const rows = getDb().prepare("SELECT * FROM audit_logs WHERE hash IS NOT NULL ORDER BY rowid").all() as Array<Record<string, unknown>>;
  let anterior: string | null = null;
  for (const r of rows) {
    const esperado = hashAuditoria([
      r.id, r.tenant_id, r.autor_id, r.autor_role, r.acao, r.entidade, r.entidade_id,
      r.antes_json, r.depois_json, r.motivo, r.criado_em, anterior,
    ]);
    if (r.hash !== esperado || (r.hash_anterior ?? null) !== anterior) return { registros: rows.length, quebradoEm: String(r.id) };
    anterior = String(r.hash);
  }
  return { registros: rows.length, quebradoEm: null };
}

export function logAudit(params: {
  tenantId: string | null;
  autorId: string;
  autorNome: string;
  autorRole: RoleId;
  acao: string;
  entidade: string;
  entidadeId: string;
  antes?: unknown;
  depois?: unknown;
  motivo: string;
  origem?: string;
}): void {
  const db = getDb();
  const id = `aud-${crypto.randomBytes(5).toString("hex")}`;
  const criadoEm = nowIso();
  const antesJson = params.antes !== undefined ? JSON.stringify(params.antes) : null;
  const depoisJson = params.depois !== undefined ? JSON.stringify(params.depois) : null;
  const ultimo = db.prepare("SELECT hash FROM audit_logs WHERE hash IS NOT NULL ORDER BY rowid DESC LIMIT 1").get() as { hash: string } | undefined;
  const hashAnterior = ultimo?.hash ?? null;
  const hash = hashAuditoria([
    id, params.tenantId, params.autorId, params.autorRole, params.acao, params.entidade, params.entidadeId,
    antesJson, depoisJson, params.motivo, criadoEm, hashAnterior,
  ]);
  db.prepare(
    `INSERT INTO audit_logs (
      id, tenant_id, autor_id, autor_nome, autor_role, acao, entidade, entidade_id,
      antes_json, depois_json, motivo, origem, criado_em, hash_anterior, hash
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
  ).run(
    id,
    params.tenantId,
    params.autorId,
    params.autorNome,
    params.autorRole,
    params.acao,
    params.entidade,
    params.entidadeId,
    antesJson,
    depoisJson,
    params.motivo,
    params.origem || "web",
    criadoEm,
    hashAnterior,
    hash
  );
}

function seedRolePermissions(db: DatabaseSync): void {
  const ins = db.prepare("INSERT OR IGNORE INTO role_permissions (role, permission) VALUES (?, ?)");
  for (const [role, perms] of Object.entries(ROLE_PERMISSIONS)) {
    for (const p of perms) {
      ins.run(role, p);
    }
  }
}

function seedIfNeeded(db: DatabaseSync): void {
  seedRolePermissions(db);
  const existingOrg = db.prepare("SELECT id FROM organizations LIMIT 1").get();
  if (existingOrg) return;

  const mode = getEnvMode();
  const now = nowIso();

  db.prepare(
    "INSERT INTO organizations (id, nome, modo, plano_entrada_brl, downsell_brl, criado_em) VALUES (?, ?, ?, ?, ?, ?)"
  ).run("nyroh-org", "Nyroh Operação de Demanda", mode, 1000, 380, now);

  // Seed 17 Agents in both demo and production modes (structural catalog)
  const agentsSeed: AgentItem[] = [
    { id: "arquiteto", nome: "Arquiteto e Coordenador (Kael)", grupo: "Núcleo", funcao: "Coordena agentes, valida provas e chama humano só em exceção.", limite: "Não gasta nem aprova sozinho.", scriptId: null, status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "auditor-guardiao", nome: "Auditor Guardião de Qualidade", grupo: "Núcleo", funcao: "Bloqueia promessa proibida, review gating e texto sem CTA.", limite: "Pode reprovar, nunca publicar.", scriptId: "auditor-qualidade-guardiao", status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "onboarding", nome: "Onboarding 48h", grupo: "Entrada", funcao: "Coleta dados essenciais, fotos, provas e acessos oficiais.", limite: "Nunca pede senha no WhatsApp.", scriptId: null, status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "diagnostico", nome: "Diagnóstico & Plano Mestre", grupo: "Entrada", funcao: "Mede vazamento real de site, SSL, SEO/GEO e atendimento.", limite: "Não inventa métrica externa.", scriptId: "diagnostico-site", status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "cerebro-cliente", nome: "Cérebro do Cliente", grupo: "Memória", funcao: "Mantém fatos, preços, regras, garantias e restrições versionadas.", limite: "Toda edição gera histórico.", scriptId: null, status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "cerebro-nicho", nome: "Cérebro do Nicho", grupo: "Memória", funcao: "Agrega aprendizados anônimos por nicho (película, refrigeração, beleza).", limite: "Zero vazamento entre clientes.", scriptId: null, status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "site-seo-geo", nome: "Site, SEO Local & GEO", grupo: "Demanda", funcao: "Estrutura landing local, Schema.org JSON-LD e prontidão para IAs.", limite: "Não promete posição no Google.", scriptId: "validador-schema-geo", status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "producao-social", nome: "Produção Social & Criativos", grupo: "Demanda", funcao: "Roteiros de Reels, carrosséis e posts com fotos reais do cliente.", limite: "Nasce em rascunho até o sim.", scriptId: null, status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "gestor-trafego", nome: "Gestor de Tráfego Google & Meta", grupo: "Demanda", funcao: "Vigia pixel/gasto e prepara campanhas sempre pausadas.", limite: "Proibido ativar verba sem aprovação.", scriptId: "vigia-trafego", status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "atendimento-wa", nome: "Gestor de Atendimento & WhatsApp", grupo: "Conversão", funcao: "Responde rápido com transparência, qualifica e passa lead quente.", limite: "Respeita janela 24h e 20h30.", scriptId: "dedup-fila", status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "reputacao", nome: "Reputação & Avaliações", grupo: "Conversão", funcao: "Pede avaliação sincera para todo cliente entregue.", limite: "Proibido review gating.", scriptId: null, status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "reativacao", nome: "Reativação de Base Antiga", grupo: "Retenção", funcao: "Identifica clientes antigos e prepara oferta de retorno.", limite: "Só dispara dentro da regra e janela.", scriptId: "dedup-fila", status: "standby", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "financeiro-cobranca", nome: "Financeiro & Cobrança", grupo: "Gestão", funcao: "Acompanha mensalidade de R$ 1.000, pagamento único de R$ 380, atrasos e caixa.", limite: "Desconto fora da regra exige Thomas.", scriptId: "calculadora-margem", status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "suporte-sucesso", nome: "Suporte & Sucesso do Cliente", grupo: "Retenção", funcao: "Cuida de risco de cancelamento e escala Raphael/Luiz → Thomas.", limite: "Crise não resolvida sobe em 1h.", scriptId: null, status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "dados-aprendizado", nome: "Dados, Aprendizado & Margem", grupo: "Gestão", funcao: "Converte custo real de LLM, script e horas em margem por conta.", limite: "Nunca inventa ROI sem venda.", scriptId: "calculadora-margem", status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "operacao-fila", nome: "Operação & Fila", grupo: "Núcleo", funcao: "Garante dedupe, retry, fila de erro e SLA mesmo sem IA.", limite: "Falha segura e rastreável.", scriptId: "dedup-fila", status: "ativo", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
    { id: "bibliotecario", nome: "Bibliotecário Distribuidor", grupo: "Memória", funcao: "Distribui scripts, playbooks e peças aprovadas entre frentes.", limite: "Só promove peça auditada.", scriptId: null, status: "standby", ultimaExecucaoEm: null, ultimaProva: null, ultimoErro: null, custoAcumuladoBrl: 0, execucoes: 0 },
  ];

  const insAgent = db.prepare(`
    INSERT INTO agents (id, nome, grupo, funcao, limite, script_id, status, ultima_execucao_em, ultima_prova, ultimo_erro, custo_acumulado_brl, execucoes)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);
  for (const a of agentsSeed) {
    insAgent.run(a.id, a.nome, a.grupo, a.funcao, a.limite, a.scriptId, a.status, a.ultimaExecucaoEm, a.ultimaProva, a.ultimoErro, a.custoAcumuladoBrl, a.execucoes);
  }

  // Seed 6 Native Deterministic Scripts
  const scriptsSeed: ScriptItem[] = [
    {
      id: "diagnostico-site",
      nome: "diagnostico-site",
      frente: "Diagnóstico & SEO",
      descricao: "Checa HTTP(S), SSL, title, description, viewport, OG, JSON-LD e CTA WhatsApp com bloqueio SSRF.",
      versao: 1,
      versoesAnteriores: [],
      codigo: "// Script nativo server/scripts-pool.ts -> runDiagnosticoSite(url)",
      execucoes: 0,
      economiaPorExecucaoBrl: 0.04,
      custoPorExecucaoBrl: 0.0001,
      origem: "nativo",
      status: "promovido",
      autorId: "sistema",
      aprovadoPorId: "auditor",
      ultimaExecucaoEm: null,
      ultimoResultado: null,
      testes: [{ nome: "Bloqueia IP local", entrada: { url: "http://127.0.0.1" }, esperadoOk: false }],
    },
    {
      id: "vigia-trafego",
      nome: "vigia-trafego",
      frente: "Tráfego",
      descricao: "Calcula gasto, receita, lucro, CAC, CPL e dispara alerta de pixel caído ou fadiga.",
      versao: 1,
      versoesAnteriores: [],
      codigo: "// Script nativo server/scripts-pool.ts -> runVigiaTrafego(campaigns)",
      execucoes: 0,
      economiaPorExecucaoBrl: 0.05,
      custoPorExecucaoBrl: 0.0001,
      origem: "nativo",
      status: "promovido",
      autorId: "sistema",
      aprovadoPorId: "auditor",
      ultimaExecucaoEm: null,
      ultimoResultado: null,
      testes: [],
    },
    {
      id: "calculadora-margem",
      nome: "calculadora-margem",
      frente: "Financeiro",
      descricao: "Calcula margem real por cliente somando LLM, scripts, infra e horas humanas.",
      versao: 1,
      versoesAnteriores: [],
      codigo: "// Script nativo server/scripts-pool.ts -> runCalculadoraMargem(...)",
      execucoes: 0,
      economiaPorExecucaoBrl: 0.03,
      custoPorExecucaoBrl: 0.0001,
      origem: "nativo",
      status: "promovido",
      autorId: "sistema",
      aprovadoPorId: "auditor",
      ultimaExecucaoEm: null,
      ultimoResultado: null,
      testes: [],
    },
    {
      id: "validador-schema-geo",
      nome: "validador-schema-geo",
      frente: "Site & GEO",
      descricao: "Gera e valida Schema.org LocalBusiness + Service + FAQPage direto do Cérebro do Cliente.",
      versao: 1,
      versoesAnteriores: [],
      codigo: "// Script nativo server/scripts-pool.ts -> runValidadorSchemaGeo(tenant, brain)",
      execucoes: 0,
      economiaPorExecucaoBrl: 0.04,
      custoPorExecucaoBrl: 0.0001,
      origem: "nativo",
      status: "promovido",
      autorId: "sistema",
      aprovadoPorId: "auditor",
      ultimaExecucaoEm: null,
      ultimoResultado: null,
      testes: [],
    },
    {
      id: "dedup-fila",
      nome: "dedup-fila",
      frente: "WhatsApp & Fila",
      descricao: "Deduplica eventos, confere janela oficial de 24h e bloqueia disparos após 20h30.",
      versao: 1,
      versoesAnteriores: [],
      codigo: "// Script nativo server/scripts-pool.ts -> runDedupFila(...)",
      execucoes: 0,
      economiaPorExecucaoBrl: 0.02,
      custoPorExecucaoBrl: 0.0001,
      origem: "nativo",
      status: "promovido",
      autorId: "sistema",
      aprovadoPorId: "auditor",
      ultimaExecucaoEm: null,
      ultimoResultado: null,
      testes: [],
    },
    {
      id: "auditor-qualidade-guardiao",
      nome: "auditor-qualidade-guardiao",
      frente: "Qualidade",
      descricao: "Bloqueia promessas proibidas no Cérebro, exageros absolutos e peças sem CTA.",
      versao: 1,
      versoesAnteriores: [],
      codigo: "// Script nativo server/scripts-pool.ts -> runAuditorGuardiao(texto, brain)",
      execucoes: 0,
      economiaPorExecucaoBrl: 0.04,
      custoPorExecucaoBrl: 0.0001,
      origem: "nativo",
      status: "promovido",
      autorId: "sistema",
      aprovadoPorId: "auditor",
      ultimaExecucaoEm: null,
      ultimoResultado: null,
      testes: [],
    },
  ];
  const insScript = db.prepare(`
    INSERT INTO scripts (id, nome, frente, descricao, versao, versoes_anteriores_json, codigo, execucoes, economia_por_execucao_brl, custo_por_execucao_brl, origem, status, autor_id, aprovado_por_id, ultima_execucao_em, ultimo_resultado, testes_json)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);
  for (const s of scriptsSeed) {
    insScript.run(
      s.id, s.nome, s.frente, s.descricao, s.versao, JSON.stringify(s.versoesAnteriores), s.codigo,
      s.execucoes, s.economiaPorExecucaoBrl, s.custoPorExecucaoBrl, s.origem, s.status,
      s.autorId, s.aprovadoPorId, s.ultimaExecucaoEm, s.ultimoResultado, JSON.stringify(s.testes)
    );
  }

  // Honest Master Checklist (partial/nao never disguised as sim!)
  const checklist: MasterChecklistItem[] = [
    { id: "chk-01", categoria: "Segurança & Auth", item: "Bootstrap protegido por login e RBAC de 9 papéis", status: "sim", evidencia: "GET /api/bootstrap exige Bearer; 401 sem token; RBAC testado no QA", donoBloqueio: null, atualizadoEm: now },
    { id: "chk-02", categoria: "Segurança & Auth", item: "Isolamento real por tenant (cliente nunca vê outro cliente)", status: "sim", evidencia: "Testes automatizados validam escopo de tenant_id e bloqueio de custos internos", donoBloqueio: null, atualizadoEm: now },
    { id: "chk-03", categoria: "Segurança & Auth", item: "Rate limit em login, IA, scripts e webhooks + proteção SSRF", status: "sim", evidencia: "server/security.ts + runDiagnosticoSite bloqueando IPs privados/loopback", donoBloqueio: null, atualizadoEm: now },
    { id: "chk-04", categoria: "Banco de Dados", item: "Persistência SQL real com migrations, transações e backup/restore", status: "sim", evidencia: "node:sqlite (30+ tabelas, FK, WAL) + backupDatabase/restore testados no QA", donoBloqueio: null, atualizadoEm: now },
    { id: "chk-05", categoria: "Banco de Dados", item: "Banco gerenciado em nuvem (Postgres/Firestore) com backup automático", status: "nao", evidencia: "SQLite local ativo; usuário recusou Firebase neste ambiente", donoBloqueio: "Thomas", atualizadoEm: now },
    { id: "chk-06", categoria: "Experiência", item: "Área do Cliente mobile-first (8 telas) separada do Cockpit (7 telas)", status: "sim", evidencia: "Rotas e payload isolados; Vektor removido da experiência Nyroh", donoBloqueio: null, atualizadoEm: now },
    { id: "chk-07", categoria: "Operação", item: "17 agentes catalogados + 6 scripts reais + fila/webhook idempotente", status: "sim", evidencia: "Webhook dedupe/retry e captura ativa mesmo com IA offline", donoBloqueio: null, atualizadoEm: now },
    { id: "chk-08", categoria: "IA & Autocriação", item: "IA trocável (Claude, Gemini ou compatível), com ferramentas, custo por decisão e limite por cliente", status: "parcial", evidencia: "Código e testes prontos; falta a chave da IA e a prova com conversas reais", donoBloqueio: "Thomas", atualizadoEm: now },
    { id: "chk-09", categoria: "IA & Autocriação", item: "Fronteira forte de sandbox em produção (container/worker isolado)", status: "parcial", evidencia: "Usa node:vm com bloqueios + auditor diferente; prod exige isolamento em SO/container", donoBloqueio: "Engenharia", atualizadoEm: now },
    { id: "chk-10", categoria: "Integrações", item: "WhatsApp Cloud API, Meta Ads, Google Ads, GBP e Gateway reais", status: "nao", evidencia: "10 adaptadores honestos prontos; aguardando credenciais OAuth/tokens oficiais", donoBloqueio: "Thomas / Cliente", atualizadoEm: now },
    { id: "chk-11", categoria: "Repositório", item: "README, manifest, smoke e scan de segredos passando", status: "sim", evidencia: "Scripts atualizados com suporte a archive/ e fallback sem .git", donoBloqueio: null, atualizadoEm: now },
    { id: "chk-12", categoria: "Repositório", item: "Tornar repositório GitHub privado (proteger inteligência)", status: "nao", evidencia: "Ação externa na conta GitHub de tgabriel324", donoBloqueio: "Thomas", atualizadoEm: now },
    { id: "chk-13", categoria: "Auditoria", item: "Auditoria humana independente (dono + cliente) com prints reais", status: "nao", evidencia: "Pendente teste com Thomas/Raphael/Luiz e 1 cliente piloto real", donoBloqueio: "Thomas / Raphael", atualizadoEm: now },
  ];
  const insChk = db.prepare("INSERT INTO master_checklist (id, categoria, item, status, evidencia, dono_bloqueio, atualizado_em) VALUES (?, ?, ?, ?, ?, ?, ?)");
  for (const c of checklist) {
    insChk.run(c.id, c.categoria, c.item, c.status, c.evidencia, c.donoBloqueio, c.atualizadoEm);
  }

  // Only seed demo tenants, users, leads, campaigns, etc. in DEMO mode!
  if (mode !== "demo") {
    return;
  }

  const tenantsSeed: Tenant[] = [
    {
      id: "alpha-peliculas",
      organizationId: "nyroh-org",
      nome: "Alpha Películas",
      marca: "Alpha Películas BH",
      nicho: "pelicula",
      cidade: "Belo Horizonte, MG",
      status: "risco",
      plano: "operacao_1000",
      mensalidadeBrl: 1000,
      verbaAnuncioBrl: 900,
      infraBrl: 65,
      horasHumanasMes: 9.5,
      custoHoraHumanaBrl: 65,
      saudeConta: "atencao",
      riscoCancelamento: true,
      motivoRisco: "Pixel fora do ar e campanha pausada aguardando correção antes de religar.",
      upgradePotencial: "Nova região (Contagem/Nova Lima) após recuperar ROAS > 3x",
      origem: "EXEMPLO",
      imagemSlot: "pelicula",
      siteUrl: "https://example.com",
      whatsappDisplay: "+55 31 90000-0101",
      etapaOnboarding: 9,
      criadoEm: hoursAgoIso(720),
    },
    {
      id: "climafrio-bh",
      organizationId: "nyroh-org",
      nome: "ClimaFrio Refrigeração",
      marca: "ClimaFrio BH",
      nicho: "refrigeracao",
      cidade: "Belo Horizonte, MG",
      status: "ativo",
      plano: "operacao_1000",
      mensalidadeBrl: 1000,
      verbaAnuncioBrl: 1500,
      infraBrl: 65,
      horasHumanasMes: 4.5,
      custoHoraHumanaBrl: 65,
      saudeConta: "saudavel",
      riscoCancelamento: false,
      motivoRisco: null,
      upgradePotencial: "Participação em contratos PMOC fechados após 90 dias",
      origem: "EXEMPLO",
      imagemSlot: "refrigeracao",
      siteUrl: "https://example.com",
      whatsappDisplay: "+55 31 90000-0202",
      etapaOnboarding: 12,
      criadoEm: hoursAgoIso(540),
    },
    {
      id: "lara-estudio",
      organizationId: "nyroh-org",
      nome: "Estúdio Lara Maquiagem",
      marca: "Lara Maquiadora",
      nicho: "beleza",
      cidade: "Savassi, Belo Horizonte",
      status: "ativo",
      plano: "downsell_380",
      mensalidadeBrl: 0,
      verbaAnuncioBrl: 1200,
      infraBrl: 55,
      horasHumanasMes: 3.0,
      custoHoraHumanaBrl: 65,
      saudeConta: "saudavel",
      riscoCancelamento: false,
      motivoRisco: null,
      upgradePotencial: "Passar do pagamento único de R$ 380 para a operação completa de R$ 1.000 por mês",
      origem: "EXEMPLO",
      imagemSlot: "beleza",
      siteUrl: "https://example.com",
      whatsappDisplay: "+55 31 90000-0303",
      etapaOnboarding: 12,
      criadoEm: hoursAgoIso(400),
    },
  ];
  const insTenant = db.prepare(`
    INSERT INTO tenants (id, organization_id, nome, marca, nicho, cidade, status, plano, mensalidade_brl, verba_anuncio_brl, infra_brl, horas_humanas_mes, custo_hora_humana_brl, saude_conta, risco_cancelamento, motivo_risco, upgrade_potencial, origem, imagem_slot, site_url, whatsapp_display, etapa_onboarding, criado_em)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);
  for (const t of tenantsSeed) {
    insTenant.run(
      t.id, t.organizationId, t.nome, t.marca, t.nicho, t.cidade, t.status, t.plano,
      t.mensalidadeBrl, t.verbaAnuncioBrl, t.infraBrl, t.horasHumanasMes, t.custoHoraHumanaBrl,
      t.saudeConta, t.riscoCancelamento ? 1 : 0, t.motivoRisco, t.upgradePotencial,
      t.origem, t.imagemSlot, t.siteUrl, t.whatsappDisplay, t.etapaOnboarding, t.criadoEm
    );
  }

  // Demo users for all 9 RBAC roles (clearly marked demo only!)
  const demoPass = hashPasswordSync("nyroh-demo-2026");
  const demoUsers: Array<[string, string, string, RoleId, string | null]> = [
    ["u-thomas", "thomas@nyroh.local", "Thomas Gabriel", "thomas", null],
    ["u-kael", "kael@nyroh.local", "Kael Coordenador", "kael", null],
    ["u-raphael", "raphael@nyroh.local", "Raphael Operação", "raphael", null],
    ["u-luiz", "luiz@nyroh.local", "Luiz Sucesso", "luiz", null],
    ["u-vitor", "vitor@nyroh.local", "Vitor Aquisição", "vitor", null],
    ["u-alpha-dono", "dono@alphapeliculas.local", "Marcos (Alpha Películas)", "cliente_dono", "alpha-peliculas"],
    ["u-alpha-equipe", "atendimento@alphapeliculas.local", "Jéssica (Equipe Alpha)", "cliente_equipe", "alpha-peliculas"],
    ["u-clima-dono", "dono@climafrio.local", "Carlos (ClimaFrio)", "cliente_dono", "climafrio-bh"],
    ["u-auditor", "auditor@nyroh.local", "Auditor Independente", "auditor", null],
    ["u-sistema", "sistema@nyroh.local", "Sistema Automático", "sistema", null],
  ];
  const insUser = db.prepare("INSERT INTO users (id, email, nome, role, tenant_id, password_hash, ativo, criado_em, ultimo_login_em) VALUES (?, ?, ?, ?, ?, ?, 1, ?, NULL)");
  for (const [id, email, nome, role, tenantId] of demoUsers) {
    insUser.run(id, email, nome, role, tenantId, demoPass, now);
  }

  // Contracts & Payments
  const contracts: Contract[] = [
    { id: "ct-alpha", tenantId: "alpha-peliculas", plano: "operacao_1000", cobranca: "mensal", valorUnicoBrl: 0, valorMensalBrl: 1000, fidelidade: false, verbaSeparada: true, status: "ativo", inicioEm: hoursAgoIso(720), proximoVencimentoEm: daysFromNowIso(5), observacoes: "Sem fidelidade. Verba de anúncio paga direto na conta do cliente.", origem: "EXEMPLO" },
    { id: "ct-clima", tenantId: "climafrio-bh", plano: "operacao_1000", cobranca: "mensal", valorUnicoBrl: 0, valorMensalBrl: 1000, fidelidade: false, verbaSeparada: true, status: "ativo", inicioEm: hoursAgoIso(540), proximoVencimentoEm: daysFromNowIso(12), observacoes: "Sem fidelidade. Verba separada no Google Ads.", origem: "EXEMPLO" },
    { id: "ct-lara", tenantId: "lara-estudio", plano: "downsell_380", cobranca: "unico", valorUnicoBrl: 380, valorMensalBrl: 0, fidelidade: false, verbaSeparada: true, status: "ativo", inicioEm: hoursAgoIso(400), proximoVencimentoEm: daysFromNowIso(19), observacoes: "Downsell limitado a 1 frente prioritária.", origem: "EXEMPLO" },
  ];
  const insCt = db.prepare("INSERT INTO contracts (id, tenant_id, plano, valor_mensal_brl, fidelidade, verba_separada, status, inicio_em, proximo_vencimento_em, observacoes, origem, cobranca, valor_unico_brl) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)");
  for (const c of contracts) {
    insCt.run(c.id, c.tenantId, c.plano, c.valorMensalBrl, c.fidelidade ? 1 : 0, c.verbaSeparada ? 1 : 0, c.status, c.inicioEm, c.proximoVencimentoEm, c.observacoes, c.origem, c.cobranca, c.valorUnicoBrl);
  }

  const payments: PaymentRecord[] = [
    { id: "pay-alpha-1", tenantId: "alpha-peliculas", contractId: "ct-alpha", competencia: "2026-12", valorBrl: 1000, metodo: "pix", status: "atrasado", vencimentoEm: hoursAgoIso(48), pagoEm: null, referenciaExterna: "EXEMPLO-PIX-001", origem: "EXEMPLO" },
    { id: "pay-clima-1", tenantId: "climafrio-bh", contractId: "ct-clima", competencia: "2026-12", valorBrl: 1000, metodo: "pix", status: "pago", vencimentoEm: hoursAgoIso(120), pagoEm: hoursAgoIso(118), referenciaExterna: "EXEMPLO-PIX-002", origem: "EXEMPLO" },
    { id: "pay-lara-1", tenantId: "lara-estudio", contractId: "ct-lara", competencia: "2026-12", valorBrl: 380, metodo: "cartao", status: "pago", vencimentoEm: hoursAgoIso(96), pagoEm: hoursAgoIso(95), referenciaExterna: "EXEMPLO-CRD-003", origem: "EXEMPLO" },
  ];
  const insPay = db.prepare("INSERT INTO payments (id, tenant_id, contract_id, competencia, valor_brl, metodo, status, vencimento_em, pago_em, referencia_externa, origem) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)");
  for (const p of payments) {
    insPay.run(p.id, p.tenantId, p.contractId, p.competencia, p.valorBrl, p.metodo, p.status, p.vencimentoEm, p.pagoEm, p.referenciaExterna, p.origem);
  }

  // Client Brains
  const brainsSeed: ClientBrain[] = [
    {
      tenantId: "alpha-peliculas",
      versao: 2,
      atualizadoEm: hoursAgoIso(24),
      servicos: ["Película de controle solar residencial", "Película de privacidade para escritórios", "Película antivandalismo para varandas e vitrines"],
      faixaPreco: "R$ 180 a R$ 340 por m²",
      cidadesBairros: ["Savassi", "Belvedere", "Buritis", "Lourdes", "Nova Lima"],
      capacidadeDiaria: "2 instalações residenciais por dia",
      horarios: "Seg–Sex 08:00–18:00 · Sáb 08:00–12:00",
      garantia: "5 anos contra bolhas e descolamento (linha arquitetônica)",
      formaPagamento: "Pix, cartão até 6x sem juros, boleto CNPJ",
      tomDeVoz: "Direto, técnico e confiável. Explica redução de calor sem prometer milagre.",
      diferenciais: ["Medição técnica no local", "Instalação limpa sem sujeira", "Linha certificada com rejeição térmica real"],
      provasAvaliacoes: ["EXEMPLO: 4,9 estrelas (62 avaliações)", "EXEMPLO: +140 varandas atendidas em BH"],
      objecoesRespostas: [
        { objecao: "Achei caro por m²", resposta: "A linha comum amarela em 1 ano. A nossa tem garantia de 5 anos e medição técnica antes de instalar." },
        { objecao: "Escurece demais?", resposta: "Temos nano-cerâmica quase transparente que reduz o calor mantendo luz natural." },
      ],
      faqs: [
        { pergunta: "Quanto tempo leva uma varanda?", resposta: "De 2 a 4 horas, sem sujeira nem cheiro forte." },
        { pergunta: "Precisa aprovar no condomínio?", resposta: "Películas neutras costumam ser liberadas; enviamos ficha técnica para o síndico." },
      ],
      podeResponderSozinho: ["Tipos de película", "Faixa de preço por m² sujeita a medição", "Coletar bairro, foto do vidro e medida aproximada"],
      exigeAprovacao: ["Desconto acima de 5%", "Orçamento fechado sem foto ou medida", "Atendimento fora de BH / Nova Lima"],
      nuncaPrometer: ["Economia exata de 50% na conta de luz", "Aprovação garantida em qualquer condomínio", "Entrega no mesmo dia sem checar agenda"],
      responsavelLeadQuente: "Marcos / Raphael",
      regrasComerciais: "Desconto máximo automático de 5% no Pix. Acima disso exige aprovação do dono.",
      logoStatus: "Logo PNG recebido (EXEMPLO)",
      fotosReaisStatus: "1 foto editorial de referência vinculada (aguardando pasta Drive real)",
      acessosOficiais: [
        { canal: "Google Meu Negócio", status: "conectado", nota: "Convite gerente aceito (EXEMPLO)" },
        { canal: "Google Ads", status: "pendente", nota: "Aguardando convite MCC oficial" },
        { canal: "Meta BM & Pixel", status: "sem_acesso", nota: "Pixel precisa ser corrigido antes de religar" },
        { canal: "WhatsApp Cloud", status: "pendente", nota: "Aguardando token oficial Meta Cloud API" },
        { canal: "Domínio & DNS", status: "pendente", nota: "Falta apontamento CNAME da landing" },
        { canal: "Instagram", status: "conectado", nota: "Perfil comercial vinculado (EXEMPLO)" },
      ],
    },
    {
      tenantId: "climafrio-bh",
      versao: 3,
      atualizadoEm: hoursAgoIso(12),
      servicos: ["Instalação Split Inverter", "Limpeza e higienização com laudo PMOC", "Manutenção preventiva para clínicas"],
      faixaPreco: "R$ 290 (limpeza) a R$ 1.800 (instalação)",
      cidadesBairros: ["Funcionários", "Savassi", "Centro", "Pampulha", "Contagem"],
      capacidadeDiaria: "4 atendimentos técnicos por dia",
      horarios: "Seg–Sex 08:00–18:00 · Plantão comercial até 20h",
      garantia: "90 dias na mão de obra e estanqueidade",
      formaPagamento: "Pix, cartão até 4x, faturamento 14 dias PJ",
      tomDeVoz: "Ágil, profissional e transparente em prazo.",
      diferenciais: ["Técnico uniformizado pontual", "Laudo PMOC digital", "Bomba de vácuo e teste com termômetro"],
      provasAvaliacoes: ["EXEMPLO: 4,8 estrelas (94 avaliações)", "EXEMPLO: 18 clínicas com contrato mensal"],
      objecoesRespostas: [{ objecao: "Só falta gás", resposta: "Gás não evapora sozinho. Testamos vazamento antes para você não perder dinheiro." }],
      faqs: [{ pergunta: "Atendem clínica odontológica?", resposta: "Sim, fora do horário de pico e com laudo PMOC." }],
      podeResponderSozinho: ["Faixa de instalação e limpeza", "Coletar BTUs e bairro"],
      exigeAprovacao: ["Contrato anual PMOC com desconto", "Plantão noturno"],
      nuncaPrometer: ["Conserto definitivo sem diagnóstico técnico", "Chegada em menos de 1 hora garantida"],
      responsavelLeadQuente: "Carlos / Raphael",
      regrasComerciais: "Sinal de 30% apenas para instalação de múltiplos splits.",
      logoStatus: "Logo recebida (EXEMPLO)",
      fotosReaisStatus: "Foto real de referência vinculada",
      acessosOficiais: [
        { canal: "Google Meu Negócio", status: "conectado", nota: "Verificado (EXEMPLO)" },
        { canal: "Google Ads", status: "conectado", nota: "Search local ativo (EXEMPLO)" },
        { canal: "Meta BM & Pixel", status: "conectado", nota: "Evento de conversa (EXEMPLO)" },
        { canal: "WhatsApp Cloud", status: "pendente", nota: "Aguardando credencial oficial" },
        { canal: "Domínio & DNS", status: "conectado", nota: "SSL ok (EXEMPLO)" },
        { canal: "Instagram", status: "conectado", nota: "Vinculado ao BM (EXEMPLO)" },
      ],
    },
    {
      tenantId: "lara-estudio",
      versao: 4,
      atualizadoEm: hoursAgoIso(6),
      servicos: ["Maquiagem social para eventos", "Noivas e madrinhas com teste prévio", "Penteado editorial"],
      faixaPreco: "R$ 220 a R$ 480 (noivas sob consulta)",
      cidadesBairros: ["Savassi", "Sion", "Lourdes", "Anchieta"],
      capacidadeDiaria: "5 atendimentos por sábado",
      horarios: "Ter–Sex 09:00–19:00 · Sáb 06:00–18:00",
      garantia: "Preparação de pele blindada de longa duração",
      formaPagamento: "Sinal de 30% no Pix + restante no dia",
      tomDeVoz: "Acolhedor, elegante e direto para reservar data.",
      diferenciais: ["Luz natural real no estúdio", "Fotos sem filtro pesado", "Horário pontual"],
      provasAvaliacoes: ["EXEMPLO: 5,0 estrelas (78 avaliações)"],
      objecoesRespostas: [{ objecao: "Dura a festa inteira?", resposta: "A preparação de pele é personalizada para segurar até o fim da festa sem pesar." }],
      faqs: [{ pergunta: "Como garantir data?", resposta: "Confirmação de data, horário e sinal de 30% via Pix." }],
      podeResponderSozinho: ["Faixa de preço e bairro", "Coletar ocasião e data desejada"],
      exigeAprovacao: ["Pacote noiva exclusivo", "Deslocamento fora de BH"],
      nuncaPrometer: ["Encaixe sem sinal confirmado", "Reembolso de sinal fora da regra de 7 dias"],
      responsavelLeadQuente: "Lara / Luiz",
      regrasComerciais: "O pagamento único de R$ 380 cobre 1 frente prioritária (social ou anúncios).",
      logoStatus: "Logo em revisão (EXEMPLO)",
      fotosReaisStatus: "Foto editorial vinculada",
      acessosOficiais: [
        { canal: "Google Meu Negócio", status: "conectado", nota: "Nota 5,0 (EXEMPLO)" },
        { canal: "Google Ads", status: "pendente", nota: "Disponível no upgrade R$ 1.000" },
        { canal: "Meta BM & Pixel", status: "conectado", nota: "Campanha exemplo ativa" },
        { canal: "WhatsApp Cloud", status: "pendente", nota: "Aguardando credencial oficial" },
        { canal: "Domínio & DNS", status: "conectado", nota: "Landing ativa (EXEMPLO)" },
        { canal: "Instagram", status: "conectado", nota: "Criativos reais prontos" },
      ],
    },
  ];
  const insBrain = db.prepare("INSERT INTO client_brains (tenant_id, versao, atualizado_em, payload_json) VALUES (?, ?, ?, ?)");
  for (const b of brainsSeed) {
    insBrain.run(b.tenantId, b.versao, b.atualizadoEm, JSON.stringify(b));
  }

  const nichesSeed: NicheBrain[] = [
    {
      nicho: "pelicula",
      titulo: "Película Residencial & Comercial",
      clientesAmostra: 4,
      cplQualificadoMedioBrl: 38,
      taxaRespostaIdealMin: 5,
      sazonalidade: "Pico out–mar (calor intenso).",
      melhoresHorarios: ["12:00–14:30", "18:30–20:15"],
      criativosVencedores: ["Antes/depois com medidor de calor", "Nano-cerâmica mantendo vista"],
      objecoesRecorrentes: ["Achei caro por m²", "Condomínio permite?", "Escurece a sala?"],
      aprendizados: [{ id: "ap-1", texto: "Pedir foto do vidro + bairro na 2ª mensagem dobra orçamento.", prova: "EXEMPLO · agregado", criadoEm: hoursAgoIso(120) }],
    },
    {
      nicho: "refrigeracao",
      titulo: "Refrigeração & PMOC",
      clientesAmostra: 3,
      cplQualificadoMedioBrl: 42,
      taxaRespostaIdealMin: 5,
      sazonalidade: "Alta constante no verão e manutenção trimestral.",
      melhoresHorarios: ["08:30–11:00", "14:00–17:30"],
      criativosVencedores: ["Vistoria com termômetro", "Contrato PMOC para clínicas"],
      objecoesRecorrentes: ["Só completar gás", "Prazo de visita"],
      aprendizados: [{ id: "ap-2", texto: "Google Search com bairro + serviço converte melhor que frio.", prova: "EXEMPLO · agregado", criadoEm: hoursAgoIso(90) }],
    },
    {
      nicho: "beleza",
      titulo: "Estética & Maquiagem Local",
      clientesAmostra: 2,
      cplQualificadoMedioBrl: 29,
      taxaRespostaIdealMin: 8,
      sazonalidade: "Picos em formaturas, casamentos e festas de fim de ano.",
      melhoresHorarios: ["18:00–21:00", "10:00–12:30"],
      criativosVencedores: ["Luz natural sem filtro pesado", "Pele resistente à festa inteira"],
      objecoesRecorrentes: ["Dura a festa toda?", "Precisa de sinal?"],
      aprendizados: [{ id: "ap-3", texto: "Confirmar data + sinal logo após orçamento evita furo de agenda.", prova: "EXEMPLO · agregado", criadoEm: hoursAgoIso(60) }],
    },
  ];
  const insNiche = db.prepare("INSERT INTO niche_brains (nicho, payload_json) VALUES (?, ?)");
  for (const n of nichesSeed) {
    insNiche.run(n.nicho, JSON.stringify(n));
  }

  // Leads, Messages, Quotes, Sales, Losses, Work Orders
  const leadsSeed: LeadItem[] = [
    {
      id: "lead-alpha-1",
      tenantId: "alpha-peliculas",
      nome: "Fernanda Costa",
      origem: "Google Search",
      bairro: "Belvedere",
      servicoInteresse: "Película solar para varanda 18m²",
      status: "quente",
      qualificado: true,
      primeiraRespostaMin: 3,
      ultimaMsgClienteEm: hoursAgoIso(1),
      resumo: "Apartamento pega sol forte à tarde. Mandou medidas aproximadas e quer visita técnica amanhã.",
      proximoPasso: "Confirmar horário da medição técnica no Belvedere.",
      responsavel: "Marcos / Raphael",
      valorEstimadoBrl: 4600,
      assumidoPorHumano: false,
      origemDado: "EXEMPLO",
      mensagens: [
        { id: "m1", autor: "cliente", texto: "Oi, quero película solar transparente para varanda de 18m² no Belvedere.", hora: "14:12" },
        { id: "m2", autor: "agente", texto: "Oi Fernanda! Sou o atendimento digital da Alpha Películas. Para 18m² trabalhamos com nano-cerâmica que barra o calor sem escurecer. Você tem foto da varanda?", hora: "14:15" },
        { id: "m3", autor: "cliente", texto: "Tenho sim, conseguem medir amanhã de manhã?", hora: "14:19" },
      ],
    },
    {
      id: "lead-alpha-2",
      tenantId: "alpha-peliculas",
      nome: "Ricardo Mendes",
      origem: "Meta Ads",
      bairro: "Savassi",
      servicoInteresse: "Película de privacidade escritório",
      status: "risco",
      qualificado: true,
      primeiraRespostaMin: 18,
      ultimaMsgClienteEm: hoursAgoIso(5),
      resumo: "Pediu orçamento urgente e ainda não recebeu retorno final do desconto solicitado.",
      proximoPasso: "Assumir agora para não perder orçamento.",
      responsavel: "Marcos",
      valorEstimadoBrl: 2900,
      assumidoPorHumano: false,
      origemDado: "EXEMPLO",
      mensagens: [
        { id: "m4", autor: "cliente", texto: "Se fechar à vista no Pix conseguem 10% de desconto?", hora: "10:05" },
      ],
    },
    {
      id: "lead-clima-1",
      tenantId: "climafrio-bh",
      nome: "Clínica Sorriso Savassi",
      origem: "Google Search",
      bairro: "Savassi",
      servicoInteresse: "Contrato PMOC 6 aparelhos",
      status: "proposta",
      qualificado: true,
      primeiraRespostaMin: 4,
      ultimaMsgClienteEm: hoursAgoIso(3),
      resumo: "Recebeu proposta mensal de preventiva com laudo PMOC digital.",
      proximoPasso: "Fazer follow-up da proposta amanhã às 10h.",
      responsavel: "Carlos",
      valorEstimadoBrl: 1450,
      assumidoPorHumano: true,
      origemDado: "EXEMPLO",
      mensagens: [
        { id: "m5", autor: "cliente", texto: "Recebi a proposta, vou alinhar com minha sócia até quinta.", hora: "11:40" },
      ],
    },
    {
      id: "lead-lara-1",
      tenantId: "lara-estudio",
      nome: "Camila Ferreira",
      origem: "Meta Ads",
      bairro: "Sion",
      servicoInteresse: "Maquiagem formatura + madrinha",
      status: "fechado",
      qualificado: true,
      primeiraRespostaMin: 5,
      ultimaMsgClienteEm: hoursAgoIso(12),
      resumo: "Data confirmada com sinal de 30% no Pix.",
      proximoPasso: "Pedir avaliação sincera no Google após o evento.",
      responsavel: "Lara",
      valorEstimadoBrl: 760,
      assumidoPorHumano: true,
      origemDado: "EXEMPLO",
      mensagens: [
        { id: "m6", autor: "cliente", texto: "Enviei o comprovante do sinal! Obrigada.", hora: "09:22" },
      ],
    },
  ];
  const insLead = db.prepare(`
    INSERT INTO leads (id, tenant_id, nome, origem, bairro, servico_interesse, status, qualificado, primeira_resposta_min, ultima_msg_cliente_em, resumo, proximo_passo, responsavel, valor_estimado_brl, assumido_por_humano, origem_dado)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);
  const insMsg = db.prepare("INSERT INTO messages (id, lead_id, tenant_id, autor, texto, hora, external_id, criado_em) VALUES (?, ?, ?, ?, ?, ?, ?, ?)");
  for (const l of leadsSeed) {
    insLead.run(
      l.id, l.tenantId, l.nome, l.origem, l.bairro, l.servicoInteresse, l.status,
      l.qualificado ? 1 : 0, l.primeiraRespostaMin, l.ultimaMsgClienteEm, l.resumo,
      l.proximoPasso, l.responsavel, l.valorEstimadoBrl, l.assumidoPorHumano ? 1 : 0, l.origemDado
    );
    for (const m of l.mensagens) {
      insMsg.run(m.id, l.id, l.tenantId, m.autor, m.texto, m.hora, null, now);
    }
  }

  db.prepare("INSERT INTO quotes (id, tenant_id, lead_id, valor_brl, descricao, status, criado_em, origem) VALUES (?, ?, ?, ?, ?, ?, ?, ?)").run(
    "qt-clima-1", "climafrio-bh", "lead-clima-1", 1450, "PMOC mensal 6 equipamentos split", "enviado", hoursAgoIso(20), "EXEMPLO"
  );
  db.prepare("INSERT INTO sales (id, tenant_id, lead_id, quote_id, valor_fechado_brl, origem_atribuida, fechado_em, origem) VALUES (?, ?, ?, ?, ?, ?, ?, ?)").run(
    "sl-lara-1", "lara-estudio", "lead-lara-1", null, 760, "Meta Ads", hoursAgoIso(12), "EXEMPLO"
  );
  db.prepare("INSERT INTO sales (id, tenant_id, lead_id, quote_id, valor_fechado_brl, origem_atribuida, fechado_em, origem) VALUES (?, ?, ?, ?, ?, ?, ?, ?)").run(
    "sl-clima-2", "climafrio-bh", "lead-clima-1", "qt-clima-1", 1800, "Google Search", hoursAgoIso(72), "EXEMPLO"
  );
  db.prepare("INSERT INTO losses (id, tenant_id, lead_id, motivo, detalhe, valor_perdido_brl, criado_em, origem) VALUES (?, ?, ?, ?, ?, ?, ?, ?)").run(
    "ls-alpha-1", "alpha-peliculas", "lead-alpha-2", "Demora no retorno", "Cliente pediu desconto à vista e aguardou resposta do dono.", 2900, hoursAgoIso(90), "EXEMPLO"
  );
  db.prepare("INSERT INTO work_orders (id, tenant_id, lead_id, titulo, status, responsavel, prazo, criado_em) VALUES (?, ?, ?, ?, ?, ?, ?, ?)").run(
    "wo-alpha-1", "alpha-peliculas", "lead-alpha-1", "Medição técnica varanda Belvedere", "aberta", "Marcos", "Amanhã 10h", now
  );

  // Campaigns
  const campsSeed: CampaignItem[] = [
    { id: "camp-alpha-meta", tenantId: "alpha-peliculas", canal: "Meta Ads", nome: "Varanda Sem Calor — BH", status: "ativa", orcamentoDiarioBrl: 35, gastoTotalBrl: 420, receitaBrl: 0, conversasQualificadas: 1, vendas: 0, cpcBrl: 3.1, frequencia: 3.6, pixelOk: false, criativoPrincipal: "Antes/depois com termômetro", diagnostico: "Pixel fora do ar + fadiga 3.6. Pausar e corrigir rastreamento.", origem: "EXEMPLO" },
    { id: "camp-alpha-draft", tenantId: "alpha-peliculas", canal: "Google Search", nome: "Película Residencial Belvedere (Rascunho)", status: "rascunho_pausado", orcamentoDiarioBrl: 40, gastoTotalBrl: 0, receitaBrl: 0, conversasQualificadas: 0, vendas: 0, cpcBrl: 0, frequencia: 0, pixelOk: false, criativoPrincipal: "Pesquisa intenção alta", diagnostico: "Pausada por segurança até aprovação do cliente e correção do Pixel.", origem: "EXEMPLO" },
    { id: "camp-clima-search", tenantId: "climafrio-bh", canal: "Google Search", nome: "PMOC Clínicas & Split BH", status: "ativa", orcamentoDiarioBrl: 50, gastoTotalBrl: 640, receitaBrl: 4850, conversasQualificadas: 14, vendas: 3, cpcBrl: 4.2, frequencia: 1.8, pixelOk: true, criativoPrincipal: "Laudo PMOC 24h", diagnostico: "Saudável e lucrativa.", origem: "EXEMPLO" },
    { id: "camp-lara-meta", tenantId: "lara-estudio", canal: "Meta Ads", nome: "Formaturas & Noivas Savassi", status: "ativa", orcamentoDiarioBrl: 35, gastoTotalBrl: 510, receitaBrl: 3920, conversasQualificadas: 19, vendas: 6, cpcBrl: 1.7, frequencia: 2.1, pixelOk: true, criativoPrincipal: "Luz natural sem filtro", diagnostico: "Excelente desempenho. Candidata a upgrade de verba.", origem: "EXEMPLO" },
  ];
  const insCamp = db.prepare(`
    INSERT INTO campaigns (id, tenant_id, canal, nome, status, orcamento_diario_brl, gasto_total_brl, receita_brl, conversas_qualificadas, vendas, cpc_brl, frequencia, pixel_ok, criativo_principal, diagnostico, origem)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);
  for (const c of campsSeed) {
    insCamp.run(c.id, c.tenantId, c.canal, c.nome, c.status, c.orcamentoDiarioBrl, c.gastoTotalBrl, c.receitaBrl, c.conversasQualificadas, c.vendas, c.cpcBrl, c.frequencia, c.pixelOk ? 1 : 0, c.criativoPrincipal, c.diagnostico, c.origem);
  }

  // Approvals (client + internal)
  const approvalsSeed: ApprovalItem[] = [
    {
      id: "dec-alpha-desconto",
      numero: 1,
      tenantId: "alpha-peliculas",
      escopo: "cliente",
      tipo: "desconto",
      titulo: "Liberar 10% no Pix para Ricardo Mendes?",
      detalhe: "Orçamento de película de privacidade para escritório na Savassi (R$ 2.900).",
      previewExato: "Mensagem proposta: \"Ricardo, consigo fechar por R$ 2.610 à vista no Pix se confirmarmos instalação nesta semana. Podemos reservar quinta às 09h?\"",
      canal: "WhatsApp",
      valorBrl: 290,
      recomendacao: "Aprovar somente se confirmar agenda desta semana (desconto acima do limite automático de 5%).",
      status: "pendente",
      comentario: null,
      decididoPor: null,
      decididoEm: null,
      criadoEm: hoursAgoIso(4),
      origem: "EXEMPLO",
    },
    {
      id: "dec-alpha-pausa",
      numero: 2,
      tenantId: "alpha-peliculas",
      escopo: "interno",
      tipo: "gastar",
      titulo: "Pausar campanha Meta Ads com Pixel quebrado?",
      detalhe: "Alpha Películas gastou R$ 420 com apenas 1 conversa qualificada e Pixel offline.",
      previewExato: "Ação: pausar conjunto \"Varanda Sem Calor — BH\" (R$ 35/dia) até corrigir Pixel e instalar Schema GEO.",
      canal: "Meta Ads",
      valorBrl: 35,
      recomendacao: "Pausar imediatamente para estancar desperdício.",
      status: "pendente",
      comentario: null,
      decididoPor: null,
      decididoEm: null,
      criadoEm: hoursAgoIso(2),
      origem: "EXEMPLO",
    },
    {
      id: "dec-lara-escala",
      numero: 3,
      tenantId: "lara-estudio",
      escopo: "cliente",
      tipo: "gastar",
      titulo: "Subir verba Meta Ads de R$ 35 para R$ 55/dia?",
      detalhe: "Campanha de formaturas gerou 6 reservas estimadas em R$ 3.920 (exemplo).",
      previewExato: "Orçamento diário atualizado: de R$ 35/dia para R$ 55/dia na campanha \"Formaturas & Noivas Savassi\" (verba paga direto na sua conta Meta).",
      canal: "Meta Ads",
      valorBrl: 55,
      recomendacao: "Aprovar aumento controlado de R$ 20/dia se ainda houver vaga na agenda.",
      status: "pendente",
      comentario: null,
      decididoPor: null,
      decididoEm: null,
      criadoEm: hoursAgoIso(6),
      origem: "EXEMPLO",
    },
  ];
  const insApp = db.prepare(`
    INSERT INTO approvals (id, numero, tenant_id, escopo, tipo, titulo, detalhe, preview_exato, canal, valor_brl, recomendacao, status, comentario, decidido_por, decidido_em, criado_em, origem)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);
  for (const a of approvalsSeed) {
    insApp.run(a.id, a.numero, a.tenantId, a.escopo, a.tipo, a.titulo, a.detalhe, a.previewExato, a.canal, a.valorBrl, a.recomendacao, a.status, a.comentario, a.decididoPor, a.decididoEm, a.criadoEm, a.origem);
  }

  // Queue Jobs
  const queueSeed: QueueJob[] = [
    { id: "job-fogo-1", tenantId: "alpha-peliculas", dedupKey: "alpha:pixel-down", tipo: "trafego", frente: "Tráfego", agenteId: "gestor-trafego", titulo: "Pixel Meta fora do ar na Alpha Películas", dono: "Raphael", prazo: "Hoje", fogo: true, bloqueio: "Aguardando permissão BM oficial", prova: "Vigia detectou pixelOk=false", proximoPasso: "Conferir evento no Events Manager", escalonamento: "Thomas se não resolver em 2h", tentativas: 2, maxTentativas: 3, status: "pending", criadoEm: hoursAgoIso(3), atualizadoEm: hoursAgoIso(1) },
    { id: "job-fogo-2", tenantId: "alpha-peliculas", dedupKey: "alpha:pay-late", tipo: "financeiro", frente: "Financeiro", agenteId: "financeiro-cobranca", titulo: "Mensalidade R$ 1.000 em atraso (48h)", dono: "Luiz", prazo: "Hoje", fogo: true, bloqueio: null, prova: "Fatura EXEMPLO-PIX-001", proximoPasso: "Enviar lembrete cordial e checar satisfação", escalonamento: "Thomas", tentativas: 1, maxTentativas: 3, status: "pending", criadoEm: hoursAgoIso(12), atualizadoEm: hoursAgoIso(2) },
    { id: "job-norm-1", tenantId: "climafrio-bh", dedupKey: "clima:pmoc-followup", tipo: "atendimento", frente: "WhatsApp", agenteId: "atendimento-wa", titulo: "Follow-up proposta PMOC Clínica Sorriso", dono: "Raphael", prazo: "Amanhã", fogo: false, bloqueio: null, prova: "Proposta qt-clima-1 enviada", proximoPasso: "Enviar mensagem consultiva dentro da janela", escalonamento: "Luiz", tentativas: 1, maxTentativas: 3, status: "pending", criadoEm: hoursAgoIso(8), atualizadoEm: hoursAgoIso(4) },
  ];
  const insJob = db.prepare(`
    INSERT INTO queue_jobs (id, tenant_id, dedup_key, tipo, frente, agente_id, titulo, dono, prazo, fogo, bloqueio, prova, proximo_passo, escalonamento, tentativas, max_tentativas, status, criado_em, atualizado_em)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);
  for (const j of queueSeed) {
    insJob.run(j.id, j.tenantId, j.dedupKey, j.tipo, j.frente, j.agenteId, j.titulo, j.dono, j.prazo, j.fogo ? 1 : 0, j.bloqueio, j.prova, j.proximoPasso, j.escalonamento, j.tentativas, j.maxTentativas, j.status, j.criadoEm, j.atualizadoEm);
  }

  // Content Assets, Site Pages, Reviews, Files, Support, Cost Ledger, Notifications, History, Diagnoses
  const assetsSeed: ContentAsset[] = [
    { id: "ast-alpha-1", tenantId: "alpha-peliculas", frente: "social", tipo: "reels_roteiro", titulo: "Antes e depois do calor na varanda", resumo: "Roteiro de 40s gravável no celular com medidor térmico.", conteudo: "Gancho (0-3s): \"Sua varanda vira forno depois das 14h?\"\nDesenvolvimento (4-28s): Mostre o vidro antes e depois da nano-cerâmica com medidor térmico real na Savassi ou Belvedere.\nCTA (29-40s): \"Manda uma foto da sua varanda no WhatsApp para agendar medição técnica com garantia de 5 anos.\"", status: "rascunho", comentarioCliente: null, qaResultado: { aprovado: true, avisos: [] }, criadoEm: hoursAgoIso(10), origem: "EXEMPLO" },
    { id: "ast-alpha-4", tenantId: "alpha-peliculas", frente: "social", tipo: "carrossel", titulo: "Película escura x nano-cerâmica: qual escolher?", resumo: "Carrossel educativo de 5 slides para síndicos e apartamentos.", conteudo: "Slide 1: Não quer escurecer a vista da sala?\nSlide 2: Película comum bloqueia luz, mas pode aquecer e amarelar.\nSlide 3: Nano-cerâmica mantém transparência com rejeição térmica real.\nSlide 4: Enviamos ficha técnica para aprovação do condomínio.\nSlide 5: Solicite medição técnica no WhatsApp.", status: "rascunho", comentarioCliente: null, qaResultado: { aprovado: true, avisos: [] }, criadoEm: hoursAgoIso(6), origem: "EXEMPLO" },
    { id: "ast-alpha-5", tenantId: "alpha-peliculas", frente: "social", tipo: "post", titulo: "Instalação limpa sem cheiro e sem sujeira", resumo: "Post estático com foto real da equipe protegendo o piso.", conteudo: "Legenda: Medo de sujeira na instalação? Nossa equipe protege o piso, trabalha com linha certificada e entrega sua varanda pronta em poucas horas. Atendemos Savassi, Belvedere, Buritis, Lourdes e Nova Lima.\n\nChame no WhatsApp para saber a faixa de valor por m² para o seu vidro.", status: "aprovado", comentarioCliente: "Aprovado para usar com a foto da última instalação no Buritis.", qaResultado: { aprovado: true, avisos: [] }, criadoEm: hoursAgoIso(18), origem: "EXEMPLO" },
    { id: "ast-alpha-2", tenantId: "alpha-peliculas", frente: "site_seo_geo", tipo: "landing", titulo: "Landing Película Solar BH (GEO)", resumo: "Estrutura pronta para Google e recomendação por IAs.", conteudo: "H1: Película de Controle Solar em BH sem Escurecer a Vista\nSub: Medição técnica no local e garantia de 5 anos.\nCTA: Pedir medição no WhatsApp.", status: "aprovado", comentarioCliente: null, qaResultado: { aprovado: true, avisos: [] }, criadoEm: hoursAgoIso(24), origem: "EXEMPLO" },
    { id: "ast-alpha-3", tenantId: "alpha-peliculas", frente: "reativacao", tipo: "reativacao_msg", titulo: "Reativação orçamentos antigos (varanda)", resumo: "Mensagem leve para clientes que pediram preço há mais de 30 dias.", conteudo: "Oi! Tudo bem? Aqui é da Alpha Películas. Ainda está pensando em reduzir o calor da varanda neste verão? Se quiser retomamos seu orçamento sem compromisso.", status: "rascunho", comentarioCliente: null, qaResultado: { aprovado: true, avisos: [] }, criadoEm: hoursAgoIso(36), origem: "EXEMPLO" },
    { id: "ast-clima-1", tenantId: "climafrio-bh", frente: "social", tipo: "post", titulo: "Checklist antes do verão: split gelando de verdade", resumo: "Post direto para empresas e residências em BH.", conteudo: "Legenda: Ar-condicionado consumindo mais energia e gelando menos? Limpeza preventiva e checagem de gás evitam parada no pico do calor. Agende visita técnica ou solicite proposta de PMOC para sua empresa no WhatsApp.", status: "aprovado", comentarioCliente: null, qaResultado: { aprovado: true, avisos: [] }, criadoEm: hoursAgoIso(14), origem: "EXEMPLO" },
    { id: "ast-clima-2", tenantId: "climafrio-bh", frente: "site_seo_geo", tipo: "landing", titulo: "Página PMOC para Clínicas e Escritórios BH", resumo: "Estrutura pronta para Google Search e recomendação por IA.", conteudo: "H1: Contrato PMOC em Belo Horizonte com Atendimento Técnico Rápido\nSub: Conformidade legal, manutenção preventiva e histórico organizado.\nCTA: Solicitar visita técnica no WhatsApp.", status: "aprovado", comentarioCliente: null, qaResultado: { aprovado: true, avisos: [] }, criadoEm: hoursAgoIso(28), origem: "EXEMPLO" },
    { id: "ast-lara-1", tenantId: "lara-estudio", frente: "social", tipo: "carrossel", titulo: "5 passos para pele durar a festa toda", resumo: "Carrossel educativo com foto real em luz natural.", conteudo: "Slide 1: Sua maquiagem derrete no meio da festa?\nSlide 2: Hidratação leve antes da base.\nSlide 3: Camadas finas resistem ao calor.\nSlide 4: Fixação pensada para flash e luz natural.\nSlide 5: Reserve sua data no WhatsApp.", status: "rascunho", comentarioCliente: null, qaResultado: { aprovado: true, avisos: [] }, criadoEm: hoursAgoIso(8), origem: "EXEMPLO" },
  ];
  const insAst = db.prepare("INSERT INTO content_assets (id, tenant_id, frente, tipo, titulo, resumo, conteudo, status, comentario_cliente, qa_resultado_json, criado_em, origem) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)");
  for (const a of assetsSeed) {
    insAst.run(a.id, a.tenantId, a.frente, a.tipo, a.titulo, a.resumo, a.conteudo, a.status, a.comentarioCliente, JSON.stringify(a.qaResultado), a.criadoEm, a.origem);
  }

  const insPage = db.prepare("INSERT INTO site_pages (id, tenant_id, slug, titulo, url, ssl_ok, seo_ok, geo_schema_ok, ultima_checagem_em, status, origem) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)");
  insPage.run("pg-alpha-1", "alpha-peliculas", "/", "Alpha Películas BH — Controle Solar", "https://example.com", 1, 1, 0, hoursAgoIso(4), "pronta_publicar", "EXEMPLO");
  insPage.run("pg-clima-1", "climafrio-bh", "/", "ClimaFrio BH — Split e PMOC", "https://example.com", 1, 1, 1, hoursAgoIso(8), "no_ar", "EXEMPLO");
  insPage.run("pg-lara-1", "lara-estudio", "/", "Estúdio Lara Maquiagem Savassi", "https://example.com", 1, 1, 1, hoursAgoIso(6), "no_ar", "EXEMPLO");

  const insRev = db.prepare("INSERT INTO reviews (id, tenant_id, cliente_nome, nota, comentario, status, criado_em, origem) VALUES (?, ?, ?, ?, ?, ?, ?, ?)");
  insRev.run("rev-alpha-1", "alpha-peliculas", "Juliana S.", 5, "Instalação super limpa na minha varanda no Lourdes.", "publicada", hoursAgoIso(120), "EXEMPLO");
  insRev.run("rev-alpha-2", "alpha-peliculas", "Pedro A.", null, "Pedido sincero enviado após entrega.", "pedido_enviado", hoursAgoIso(24), "EXEMPLO");
  insRev.run("rev-clima-1", "climafrio-bh", "Clínica Vida", 5, "Pontuais e entregaram o laudo PMOC no mesmo dia.", "publicada", hoursAgoIso(90), "EXEMPLO");

  const insFile = db.prepare("INSERT INTO files (id, tenant_id, categoria, titulo, resumo, tamanho_label, criado_em, origem) VALUES (?, ?, ?, ?, ?, ?, ?, ?)");
  insFile.run("fil-alpha-1", "alpha-peliculas", "contrato", "Contrato Operação Nyroh (Sem Fidelidade)", "Plano R$ 1.000/mês com verba paga direto nas contas do cliente.", "EXEMPLO · resumo", hoursAgoIso(720), "EXEMPLO");
  insFile.run("fil-alpha-2", "alpha-peliculas", "diagnostico", "Diagnóstico Inicial — Vazamento de Pixel e GEO", "Lista priorizada de correções técnicas.", "EXEMPLO · relatório", hoursAgoIso(200), "EXEMPLO");
  insFile.run("fil-clima-1", "climafrio-bh", "relatorio", "Relatório Mensal de Resultado", "Leads, orçamentos e receita atribuída.", "EXEMPLO · relatório", hoursAgoIso(48), "EXEMPLO");

  const supportSeed: SupportTicket[] = [
    {
      id: "sup-alpha-1",
      tenantId: "alpha-peliculas",
      titulo: "Revisar anúncio antes de religar Meta Ads",
      descricao: "Quero confirmar o novo texto e a correção do pixel antes de voltar a investir.",
      prioridade: "alta",
      status: "em_atendimento",
      responsavelAtual: "Raphael",
      abertoPor: "Marcos (Alpha Películas)",
      criadoEm: hoursAgoIso(10),
      atualizadoEm: hoursAgoIso(2),
      mensagens: [
        { id: "sm1", autor: "Marcos (Alpha Películas)", papel: "cliente_dono", texto: "Prefiro manter pausado até conferirmos o Pixel.", criadoEm: hoursAgoIso(10) },
        { id: "sm2", autor: "Raphael Operação", papel: "raphael", texto: "Combinado! Já está travado em pausa. Assim que o convite BM for aceito, validamos e pedimos seu ok.", criadoEm: hoursAgoIso(2) },
      ],
    },
  ];
  const insSup = db.prepare("INSERT INTO support_tickets (id, tenant_id, titulo, descricao, prioridade, status, responsavel_atual, aberto_por, criado_em, atualizado_em, mensagens_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)");
  for (const s of supportSeed) {
    insSup.run(s.id, s.tenantId, s.titulo, s.descricao, s.prioridade, s.status, s.responsavelAtual, s.abertoPor, s.criadoEm, s.atualizadoEm, JSON.stringify(s.mensagens));
  }

  const insCost = db.prepare("INSERT INTO cost_ledger (id, tenant_id, tipo, acao, custo_brl, tokens, horas, criado_em) VALUES (?, ?, ?, ?, ?, ?, ?, ?)");
  insCost.run("cst-1", "alpha-peliculas", "llm", "Diagnóstico + rascunhos sociais", 1.85, 22400, 0, hoursAgoIso(48));
  insCost.run("cst-2", "alpha-peliculas", "script", "Vigia + Guardião (18 execuções)", 0.0018, 0, 0, hoursAgoIso(2));
  insCost.run("cst-3", "climafrio-bh", "llm", "Copy Search + atendimento", 1.12, 14100, 0, hoursAgoIso(36));
  insCost.run("cst-4", "lara-estudio", "llm", "Lote criativos + WhatsApp", 0.78, 9800, 0, hoursAgoIso(12));

  db.prepare("INSERT INTO diagnoses (id, tenant_id, url, criado_em, checks_json, analise_ia, roadmap_json, origem) VALUES (?, ?, ?, ?, ?, ?, ?, ?)").run(
    "diag-alpha-1", "alpha-peliculas", "https://example.com", hoursAgoIso(48),
    JSON.stringify({ ssl: true, hasJsonLd: false, hasWhatsApp: true }),
    "Principal vazamento atual: Pixel Meta fora do ar e ausência de Schema JSON-LD local.",
    JSON.stringify([
      { prioridade: "alta", acao: "Corrigir Pixel Meta antes de religar mídia", impacto: "Evita desperdício de verba", frente: "Tráfego" },
      { prioridade: "alta", acao: "Responder orçamento pendente de Ricardo Mendes", impacto: "R$ 2.900 em jogo", frente: "WhatsApp" },
      { prioridade: "media", acao: "Publicar Schema JSON-LD gerado do Cérebro", impacto: "Melhora leitura por Google e IAs", frente: "Site & GEO" },
    ]),
    "EXEMPLO"
  );

  db.prepare("INSERT INTO variables_history (id, tenant_id, chave, camada, valor_anterior, valor_novo, versao, autor, motivo, criado_em) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)").run(
    "vh-1", "alpha-peliculas", "cerebro.cliente.v2", "cliente", "v1", "v2", 2, "Raphael Operação", "Incluiu regra de nunca prometer aprovação garantida em condomínio.", hoursAgoIso(24)
  );

  db.prepare("INSERT INTO notifications (id, tenant_id, para_role, titulo, texto, lida, criado_em) VALUES (?, ?, ?, ?, ?, 0, ?)").run(
    "nt-1", "alpha-peliculas", "cliente_dono", "1 decisão esperando seu sim", "Ricardo Mendes pediu 10% de desconto no Pix (R$ 2.900).", hoursAgoIso(4)
  );

  logAudit({
    tenantId: null,
    autorId: "u-sistema",
    autorNome: "Sistema Automático",
    autorRole: "sistema",
    acao: "seed_demo_initialized",
    entidade: "organization",
    entidadeId: "nyroh-org",
    motivo: "Banco SQLite demo inicializado com dados claramente marcados como EXEMPLO.",
    origem: "boot",
  });
}

export async function backupDatabase(customName?: string): Promise<{ filePath: string; bytes: number; createdAt: string }> {
  const db = getDb();
  const dir = getBackupDir();
  fs.mkdirSync(dir, { recursive: true });
  const stamp = new Date().toISOString().replace(/[:.]/g, "-");
  const fileName = customName ? path.basename(customName) : `nyroh-backup-${stamp}.db`;
  const dest = path.join(dir, fileName);
  for (const suffix of ["", "-wal", "-shm"]) {
    if (fs.existsSync(dest + suffix)) fs.unlinkSync(dest + suffix);
  }
  await sqliteBackup(db, dest);
  const stat = fs.statSync(dest);
  return { filePath: dest, bytes: stat.size, createdAt: nowIso() };
}

export function restoreDatabaseFromBackup(backupFilePath: string): void {
  const resolved = path.resolve(backupFilePath);
  if (!fs.existsSync(resolved)) {
    throw new Error("Arquivo de backup não encontrado.");
  }
  const target = getDbPath();
  closeDb();
  // Remove target and stale WAL/SHM sidecars BEFORE restoring
  for (const suffix of ["", "-wal", "-shm"]) {
    if (fs.existsSync(target + suffix)) fs.unlinkSync(target + suffix);
  }
  fs.copyFileSync(resolved, target);
  // Ensure no leftover sidecars exist alongside restored file
  for (const suffix of ["-wal", "-shm"]) {
    if (fs.existsSync(target + suffix)) fs.unlinkSync(target + suffix);
  }
  getDb();
}

export function resetDemoDatabase(): void {
  if (getEnvMode() === "production") {
    throw new Error("Reset de demonstração é bloqueado em modo produção.");
  }
  const target = getDbPath();
  closeDb();
  for (const suffix of ["", "-wal", "-shm"]) {
    if (fs.existsSync(target + suffix)) fs.unlinkSync(target + suffix);
  }
  getDb();
}

// --- Read Helpers ---
export function getOrganization(): Organization {
  const r = getDb().prepare("SELECT * FROM organizations LIMIT 1").get() as Record<string, unknown>;
  return {
    id: String(r.id),
    nome: String(r.nome),
    modo: (r.modo as "demo" | "production") || getEnvMode(),
    planoEntradaBrl: Number(r.plano_entrada_brl),
    downsellBrl: Number(r.downsell_brl),
    criadoEm: String(r.criado_em),
  };
}

export function listTenants(tenantId?: string | null): Tenant[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM tenants WHERE id = ? ORDER BY nome").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM tenants ORDER BY nome").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    organizationId: String(r.organization_id),
    nome: String(r.nome),
    marca: String(r.marca),
    nicho: r.nicho as Tenant["nicho"],
    cidade: String(r.cidade),
    status: r.status as Tenant["status"],
    plano: r.plano as Tenant["plano"],
    mensalidadeBrl: Number(r.mensalidade_brl),
    verbaAnuncioBrl: Number(r.verba_anuncio_brl),
    infraBrl: Number(r.infra_brl),
    horasHumanasMes: Number(r.horas_humanas_mes),
    custoHoraHumanaBrl: Number(r.custo_hora_humana_brl),
    saudeConta: r.saude_conta as Tenant["saudeConta"],
    riscoCancelamento: Boolean(r.risco_cancelamento),
    motivoRisco: r.motivo_risco ? String(r.motivo_risco) : null,
    upgradePotencial: r.upgrade_potencial ? String(r.upgrade_potencial) : null,
    origem: r.origem as Tenant["origem"],
    imagemSlot: r.imagem_slot as Tenant["imagemSlot"],
    siteUrl: String(r.site_url),
    whatsappDisplay: String(r.whatsapp_display),
    etapaOnboarding: Number(r.etapa_onboarding),
    criadoEm: String(r.criado_em),
  }));
}

export function listUsersPublic(): UserAccount[] {
  const rows = getDb().prepare("SELECT id, email, nome, role, tenant_id, ativo, criado_em, ultimo_login_em FROM users ORDER BY criado_em").all() as Array<Record<string, unknown>>;
  return rows.map((r) => ({
    id: String(r.id),
    email: String(r.email),
    nome: String(r.nome),
    role: r.role as RoleId,
    tenantId: r.tenant_id ? String(r.tenant_id) : null,
    ativo: Boolean(r.ativo),
    criadoEm: String(r.criado_em),
    ultimoLoginEm: r.ultimo_login_em ? String(r.ultimo_login_em) : null,
  }));
}

export function listContracts(tenantId?: string | null): Contract[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM contracts WHERE tenant_id = ?").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM contracts").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    plano: r.plano as Contract["plano"],
    cobranca: r.cobranca as Contract["cobranca"],
    valorUnicoBrl: Number(r.valor_unico_brl),
    valorMensalBrl: Number(r.valor_mensal_brl),
    fidelidade: Boolean(r.fidelidade),
    verbaSeparada: Boolean(r.verba_separada),
    status: r.status as Contract["status"],
    inicioEm: String(r.inicio_em),
    proximoVencimentoEm: String(r.proximo_vencimento_em),
    observacoes: String(r.observacoes),
    origem: r.origem as Contract["origem"],
  }));
}

export function listPayments(tenantId?: string | null): PaymentRecord[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM payments WHERE tenant_id = ? ORDER BY vencimento_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM payments ORDER BY vencimento_em DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    contractId: String(r.contract_id),
    competencia: String(r.competencia),
    valorBrl: Number(r.valor_brl),
    metodo: r.metodo as PaymentRecord["metodo"],
    status: r.status as PaymentRecord["status"],
    vencimentoEm: String(r.vencimento_em),
    pagoEm: r.pago_em ? String(r.pago_em) : null,
    referenciaExterna: r.referencia_externa ? String(r.referencia_externa) : null,
    origem: r.origem as PaymentRecord["origem"],
  }));
}

export function listClientBrains(tenantId?: string | null): ClientBrain[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT payload_json FROM client_brains WHERE tenant_id = ?").all(tenantId) as Array<{ payload_json: string }>)
    : (getDb().prepare("SELECT payload_json FROM client_brains").all() as Array<{ payload_json: string }>);
  return rows.map((r) => JSON.parse(r.payload_json) as ClientBrain);
}

export function listNicheBrains(): NicheBrain[] {
  const rows = getDb().prepare("SELECT payload_json FROM niche_brains").all() as Array<{ payload_json: string }>;
  return rows.map((r) => JSON.parse(r.payload_json) as NicheBrain);
}

export function listLeads(tenantId?: string | null): LeadItem[] {
  const db = getDb();
  const rows = tenantId
    ? (db.prepare("SELECT * FROM leads WHERE tenant_id = ? ORDER BY ultima_msg_cliente_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (db.prepare("SELECT * FROM leads ORDER BY ultima_msg_cliente_em DESC").all() as Array<Record<string, unknown>>);
  const msgStmt = db.prepare("SELECT * FROM messages WHERE lead_id = ? ORDER BY criado_em ASC, rowid ASC");
  const iaStmt = db.prepare("SELECT id, proposta_json, estado, criado_em FROM ia_decisoes WHERE lead_id = ? ORDER BY criado_em DESC, rowid DESC LIMIT 1");
  return rows.map((r) => {
    const ia = iaStmt.get(String(r.id)) as { id: string; proposta_json: string; estado: string; criado_em: string } | undefined;
    // Chegou mensagem nova depois do texto pronto: ele não responde mais ao que a pessoa disse.
    const vale = ia && (ia.estado === "sugerida" || ia.estado === "falhou") && ia.criado_em >= String(r.ultima_msg_cliente_em);
    const msgs = msgStmt.all(String(r.id)) as Array<Record<string, unknown>>;
    return {
      id: String(r.id),
      tenantId: String(r.tenant_id),
      nome: String(r.nome),
      origem: String(r.origem),
      bairro: String(r.bairro),
      servicoInteresse: String(r.servico_interesse),
      status: r.status as LeadItem["status"],
      qualificado: Boolean(r.qualificado),
      primeiraRespostaMin: Number(r.primeira_resposta_min),
      ultimaMsgClienteEm: String(r.ultima_msg_cliente_em),
      resumo: String(r.resumo),
      proximoPasso: String(r.proximo_passo),
      responsavel: String(r.responsavel),
      valorEstimadoBrl: Number(r.valor_estimado_brl),
      assumidoPorHumano: Boolean(r.assumido_por_humano),
      telefone: r.telefone ? String(r.telefone) : null,
      optOut: Boolean(r.opt_out),
      sugestao: vale ? { ...(JSON.parse(ia.proposta_json) as SugestaoIa), id: ia.id, estado: ia.estado as SugestaoIa["estado"], criadoEm: ia.criado_em } : null,
      origemDado: r.origem_dado as LeadItem["origemDado"],
      mensagens: msgs.map((m) => ({
        id: String(m.id),
        autor: m.autor as "cliente" | "agente" | "humano",
        texto: String(m.texto),
        hora: String(m.hora),
        externalId: m.external_id ? String(m.external_id) : undefined,
        envio: m.envio as LeadItem["mensagens"][number]["envio"],
      })),
    };
  });
}

export function listQuotes(tenantId?: string | null): QuoteItem[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM quotes WHERE tenant_id = ? ORDER BY criado_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM quotes ORDER BY criado_em DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    leadId: String(r.lead_id),
    valorBrl: Number(r.valor_brl),
    descricao: String(r.descricao),
    status: r.status as QuoteItem["status"],
    criadoEm: String(r.criado_em),
    origem: r.origem as QuoteItem["origem"],
  }));
}

export function listSales(tenantId?: string | null): SaleItem[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM sales WHERE tenant_id = ? ORDER BY fechado_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM sales ORDER BY fechado_em DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    leadId: String(r.lead_id),
    quoteId: r.quote_id ? String(r.quote_id) : null,
    valorFechadoBrl: Number(r.valor_fechado_brl),
    origemAtribuida: String(r.origem_atribuida),
    fechadoEm: String(r.fechado_em),
    motivo: r.motivo ? String(r.motivo) : null,
    origem: r.origem as SaleItem["origem"],
  }));
}

export function listLosses(tenantId?: string | null): LossItem[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM losses WHERE tenant_id = ? ORDER BY criado_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM losses ORDER BY criado_em DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    leadId: String(r.lead_id),
    motivo: String(r.motivo),
    detalhe: String(r.detalhe),
    valorPerdidoBrl: Number(r.valor_perdido_brl),
    criadoEm: String(r.criado_em),
    origem: r.origem as LossItem["origem"],
  }));
}

export function listWorkOrders(tenantId?: string | null): WorkOrderItem[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM work_orders WHERE tenant_id = ? ORDER BY criado_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM work_orders ORDER BY criado_em DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    leadId: r.lead_id ? String(r.lead_id) : null,
    titulo: String(r.titulo),
    status: r.status as WorkOrderItem["status"],
    responsavel: String(r.responsavel),
    prazo: String(r.prazo),
    criadoEm: String(r.criado_em),
  }));
}

export function listQueueJobs(tenantId?: string | null): QueueJob[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM queue_jobs WHERE tenant_id = ? ORDER BY fogo DESC, criado_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM queue_jobs ORDER BY fogo DESC, criado_em DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    dedupKey: String(r.dedup_key),
    tipo: String(r.tipo),
    frente: String(r.frente),
    agenteId: String(r.agente_id),
    titulo: String(r.titulo),
    dono: String(r.dono),
    prazo: String(r.prazo),
    fogo: Boolean(r.fogo),
    bloqueio: r.bloqueio ? String(r.bloqueio) : null,
    prova: r.prova ? String(r.prova) : null,
    proximoPasso: String(r.proximo_passo),
    escalonamento: String(r.escalonamento),
    tentativas: Number(r.tentativas),
    maxTentativas: Number(r.max_tentativas),
    status: r.status as QueueJob["status"],
    criadoEm: String(r.criado_em),
    atualizadoEm: String(r.atualizado_em),
  }));
}

export function listAgents(): AgentItem[] {
  const rows = getDb().prepare("SELECT * FROM agents ORDER BY grupo, nome").all() as Array<Record<string, unknown>>;
  return rows.map((r) => ({
    id: String(r.id),
    nome: String(r.nome),
    grupo: String(r.grupo),
    funcao: String(r.funcao),
    limite: String(r.limite),
    scriptId: r.script_id ? String(r.script_id) : null,
    status: r.status as AgentItem["status"],
    ultimaExecucaoEm: r.ultima_execucao_em ? String(r.ultima_execucao_em) : null,
    ultimaProva: r.ultima_prova ? String(r.ultima_prova) : null,
    ultimoErro: r.ultimo_erro ? String(r.ultimo_erro) : null,
    custoAcumuladoBrl: Number(r.custo_acumulado_brl),
    execucoes: Number(r.execucoes),
  }));
}

export function listScripts(): ScriptItem[] {
  const rows = getDb().prepare("SELECT * FROM scripts ORDER BY origem DESC, nome").all() as Array<Record<string, unknown>>;
  return rows.map((r) => ({
    id: String(r.id),
    nome: String(r.nome),
    frente: String(r.frente),
    descricao: String(r.descricao),
    versao: Number(r.versao),
    versoesAnteriores: JSON.parse(String(r.versoes_anteriores_json || "[]")),
    codigo: String(r.codigo),
    execucoes: Number(r.execucoes),
    economiaPorExecucaoBrl: Number(r.economia_por_execucao_brl),
    custoPorExecucaoBrl: Number(r.custo_por_execucao_brl),
    origem: r.origem as ScriptItem["origem"],
    status: r.status as ScriptItem["status"],
    autorId: String(r.autor_id),
    aprovadoPorId: r.aprovado_por_id ? String(r.aprovado_por_id) : null,
    ultimaExecucaoEm: r.ultima_execucao_em ? String(r.ultima_execucao_em) : null,
    ultimoResultado: r.ultimo_resultado ? String(r.ultimo_resultado) : null,
    testes: JSON.parse(String(r.testes_json || "[]")),
  }));
}

export function listContentAssets(tenantId?: string | null): ContentAsset[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM content_assets WHERE tenant_id = ? ORDER BY criado_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM content_assets ORDER BY criado_em DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    frente: r.frente as ContentAsset["frente"],
    tipo: r.tipo as ContentAsset["tipo"],
    titulo: String(r.titulo),
    resumo: String(r.resumo),
    conteudo: String(r.conteudo),
    status: r.status as ContentAsset["status"],
    comentarioCliente: r.comentario_cliente ? String(r.comentario_cliente) : null,
    qaResultado: r.qa_resultado_json ? JSON.parse(String(r.qa_resultado_json)) : null,
    criadoEm: String(r.criado_em),
    origem: r.origem as ContentAsset["origem"],
  }));
}

export function listCampaigns(tenantId?: string | null): CampaignItem[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM campaigns WHERE tenant_id = ? ORDER BY rowid DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM campaigns ORDER BY rowid DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    canal: r.canal as CampaignItem["canal"],
    nome: String(r.nome),
    status: r.status as CampaignItem["status"],
    orcamentoDiarioBrl: Number(r.orcamento_diario_brl),
    gastoTotalBrl: Number(r.gasto_total_brl),
    receitaBrl: Number(r.receita_brl),
    conversasQualificadas: Number(r.conversas_qualificadas),
    vendas: Number(r.vendas),
    cpcBrl: Number(r.cpc_brl),
    frequencia: Number(r.frequencia),
    pixelOk: Boolean(r.pixel_ok),
    criativoPrincipal: String(r.criativo_principal),
    diagnostico: String(r.diagnostico),
    origem: r.origem as CampaignItem["origem"],
  }));
}

export function listSitePages(tenantId?: string | null): SitePageItem[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM site_pages WHERE tenant_id = ?").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM site_pages").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    slug: String(r.slug),
    titulo: String(r.titulo),
    url: String(r.url),
    sslOk: Boolean(r.ssl_ok),
    seoOk: Boolean(r.seo_ok),
    geoSchemaOk: Boolean(r.geo_schema_ok),
    ultimaChecagemEm: r.ultima_checagem_em ? String(r.ultima_checagem_em) : null,
    status: r.status as SitePageItem["status"],
    origem: r.origem as SitePageItem["origem"],
  }));
}

export function listReviews(tenantId?: string | null): ReviewItem[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM reviews WHERE tenant_id = ? ORDER BY criado_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM reviews ORDER BY criado_em DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    clienteNome: String(r.cliente_nome),
    nota: r.nota === null || r.nota === undefined ? null : Number(r.nota),
    comentario: String(r.comentario),
    status: r.status as ReviewItem["status"],
    criadoEm: String(r.criado_em),
    origem: r.origem as ReviewItem["origem"],
  }));
}

export function listApprovals(tenantId?: string | null, escopo?: "cliente" | "interno"): ApprovalItem[] {
  let rows: Array<Record<string, unknown>>;
  if (tenantId && escopo) {
    rows = getDb().prepare("SELECT * FROM approvals WHERE tenant_id = ? AND escopo = ? ORDER BY numero DESC").all(tenantId, escopo) as Array<Record<string, unknown>>;
  } else if (tenantId) {
    rows = getDb().prepare("SELECT * FROM approvals WHERE tenant_id = ? ORDER BY numero DESC").all(tenantId) as Array<Record<string, unknown>>;
  } else {
    rows = getDb().prepare("SELECT * FROM approvals ORDER BY numero DESC").all() as Array<Record<string, unknown>>;
  }
  return rows.map((r) => ({
    id: String(r.id),
    numero: Number(r.numero),
    tenantId: String(r.tenant_id),
    escopo: r.escopo as ApprovalItem["escopo"],
    tipo: r.tipo as ApprovalItem["tipo"],
    titulo: String(r.titulo),
    detalhe: String(r.detalhe),
    previewExato: String(r.preview_exato),
    canal: String(r.canal),
    valorBrl: r.valor_brl === null || r.valor_brl === undefined ? null : Number(r.valor_brl),
    recomendacao: String(r.recomendacao),
    status: r.status as ApprovalItem["status"],
    comentario: r.comentario ? String(r.comentario) : null,
    decididoPor: r.decidido_por ? String(r.decidido_por) : null,
    decididoEm: r.decidido_em ? String(r.decidido_em) : null,
    criadoEm: String(r.criado_em),
    expiraEm: r.expira_em ? String(r.expira_em) : null,
    consumidaEm: r.consumida_em ? String(r.consumida_em) : null,
    origem: r.origem as ApprovalItem["origem"],
  }));
}

export function listFiles(tenantId?: string | null): FileItem[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM files WHERE tenant_id = ? ORDER BY criado_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM files ORDER BY criado_em DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    categoria: r.categoria as FileItem["categoria"],
    titulo: String(r.titulo),
    resumo: String(r.resumo),
    tamanhoLabel: String(r.tamanho_label),
    criadoEm: String(r.criado_em),
    origem: r.origem as FileItem["origem"],
    hasBinary: Boolean(r.stored_name),
    mimeType: r.mime_type ? String(r.mime_type) : null,
    originalName: r.original_name ? String(r.original_name) : null,
    uploadedBy: r.uploaded_by ? String(r.uploaded_by) : null,
  }));
}

export function listAuditLogs(limit = 100): AuditLogItem[] {
  const rows = getDb().prepare("SELECT * FROM audit_logs ORDER BY criado_em DESC LIMIT ?").all(limit) as Array<Record<string, unknown>>;
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: r.tenant_id ? String(r.tenant_id) : null,
    autorId: String(r.autor_id),
    autorNome: String(r.autor_nome),
    autorRole: r.autor_role as RoleId,
    acao: String(r.acao),
    entidade: String(r.entidade),
    entidadeId: String(r.entidade_id),
    antesJson: r.antes_json ? String(r.antes_json) : null,
    depoisJson: r.depois_json ? String(r.depois_json) : null,
    motivo: String(r.motivo),
    origem: String(r.origem),
    criadoEm: String(r.criado_em),
  }));
}

export function listCostLedger(tenantId?: string | null): CostLedgerEntry[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM cost_ledger WHERE tenant_id = ? ORDER BY criado_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM cost_ledger ORDER BY criado_em DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    tipo: r.tipo as CostLedgerEntry["tipo"],
    acao: String(r.acao),
    custoBrl: Number(r.custo_brl),
    tokens: Number(r.tokens),
    horas: Number(r.horas),
    criadoEm: String(r.criado_em),
  }));
}

export function listSupportTickets(tenantId?: string | null): SupportTicket[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM support_tickets WHERE tenant_id = ? ORDER BY atualizado_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM support_tickets ORDER BY atualizado_em DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    titulo: String(r.titulo),
    descricao: String(r.descricao),
    prioridade: r.prioridade as SupportTicket["prioridade"],
    status: r.status as SupportTicket["status"],
    responsavelAtual: String(r.responsavel_atual),
    abertoPor: String(r.aberto_por),
    criadoEm: String(r.criado_em),
    atualizadoEm: String(r.atualizado_em),
    mensagens: JSON.parse(String(r.mensagens_json || "[]")),
  }));
}

export function listNotifications(tenantId?: string | null, papeis?: string[]): NotificationItem[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM notifications WHERE tenant_id = ? ORDER BY criado_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM notifications ORDER BY criado_em DESC").all() as Array<Record<string, unknown>>);
  return rows.filter((r) => !papeis || papeis.includes(String(r.para_role))).map((r) => ({
    id: String(r.id),
    tenantId: r.tenant_id ? String(r.tenant_id) : null,
    paraRole: String(r.para_role),
    titulo: String(r.titulo),
    texto: String(r.texto),
    lida: Boolean(r.lida),
    criadoEm: String(r.criado_em),
  }));
}

export function listVariablesHistory(limit = 60): VariableChange[] {
  const rows = getDb().prepare("SELECT * FROM variables_history ORDER BY criado_em DESC LIMIT ?").all(limit) as Array<Record<string, unknown>>;
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    chave: String(r.chave),
    camada: r.camada as VariableChange["camada"],
    valorAnterior: String(r.valor_anterior),
    valorNovo: String(r.valor_novo),
    versao: Number(r.versao),
    autor: String(r.autor),
    motivo: String(r.motivo),
    criadoEm: String(r.criado_em),
  }));
}

export function listDiagnoses(tenantId?: string | null): DiagnosisRecord[] {
  const rows = tenantId
    ? (getDb().prepare("SELECT * FROM diagnoses WHERE tenant_id = ? ORDER BY criado_em DESC").all(tenantId) as Array<Record<string, unknown>>)
    : (getDb().prepare("SELECT * FROM diagnoses ORDER BY criado_em DESC").all() as Array<Record<string, unknown>>);
  return rows.map((r) => ({
    id: String(r.id),
    tenantId: String(r.tenant_id),
    url: String(r.url),
    criadoEm: String(r.criado_em),
    checks: JSON.parse(String(r.checks_json || "{}")),
    analiseIa: r.analise_ia ? String(r.analise_ia) : null,
    roadmap: JSON.parse(String(r.roadmap_json || "[]")),
    origem: r.origem as DiagnosisRecord["origem"],
  }));
}

export function listWebhookEvents(limit = 50): WebhookEvent[] {
  const rows = getDb().prepare("SELECT * FROM webhook_events ORDER BY recebido_em DESC LIMIT ?").all(limit) as Array<Record<string, unknown>>;
  return rows.map((r) => ({
    id: String(r.id),
    provider: String(r.provider),
    externalEventId: String(r.external_event_id),
    tenantId: r.tenant_id ? String(r.tenant_id) : null,
    status: r.status as WebhookEvent["status"],
    tentativas: Number(r.tentativas),
    resumo: String(r.resumo),
    erro: r.erro ? String(r.erro) : null,
    recebidoEm: String(r.recebido_em),
  }));
}

export function listMasterChecklist(): MasterChecklistItem[] {
  const rows = getDb().prepare("SELECT * FROM master_checklist ORDER BY id").all() as Array<Record<string, unknown>>;
  return rows.map((r) => ({
    id: String(r.id),
    categoria: String(r.categoria),
    item: String(r.item),
    status: r.status as MasterChecklistItem["status"],
    evidencia: String(r.evidencia),
    donoBloqueio: r.dono_bloqueio ? String(r.dono_bloqueio) : null,
    atualizadoEm: String(r.atualizado_em),
  }));
}

export function computeAllMargins(): MarginReport[] {
  const tenants = listTenants();
  const ledger = listCostLedger();
  const contratos = listContracts();
  const mes = nowIso().slice(0, 7);
  return tenants.map((t) => {
    const contrato = contratos.find((c) => c.tenantId === t.id);
    const unico = contrato?.cobranca === "unico";
    // Mensalidade se compara com o custo do mês. Pagamento único, com tudo que já custou.
    const entries = ledger.filter((e) => e.tenantId === t.id && (unico || e.criadoEm.startsWith(mes)));
    const llm = entries.filter((e) => e.tipo === "llm").reduce((acc, e) => acc + e.custoBrl, 0);
    const script = entries.filter((e) => e.tipo === "script").reduce((acc, e) => acc + e.custoBrl, 0);
    const base = runCalculadoraMargem(t, llm, script, unico ? "unico" : "mensal", unico ? contrato!.valorUnicoBrl : t.mensalidadeBrl);
    return { ...base, plano: t.plano };
  });
}
