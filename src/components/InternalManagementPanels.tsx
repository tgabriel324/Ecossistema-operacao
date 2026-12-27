import { useEffect, useState } from "react";
import { CheckSquare, Plus, Square, UserPlus } from "lucide-react";
import type {
  ClientBrain,
  IntegrationAdapter,
  InternalBootstrap,
  NicheBrain,
  RoleId,
  Tenant,
  UserAccount,
} from "../../shared/types.ts";
import { api, formatBrl, formatDateTime } from "../lib/api.ts";

const ONBOARDING_STEPS = [
  "Pagamento confirmado",
  "Contrato e plano ativos",
  "Informações essenciais coletadas",
  "Fotos reais, logo e provas",
  "Acessos oficiais (sem senha)",
  "Cérebro do Cliente aprovado",
  "Diagnóstico inicial",
  "Plano por gargalo",
  "Site, Google, social e tráfego preparados",
  "Aprovações iniciais",
  "Operação no ar",
  "Acesso do cliente liberado",
];

const ROLE_OPTIONS: Array<{ value: RoleId; label: string }> = [
  { value: "thomas", label: "Thomas (Dono Nyroh)" },
  { value: "kael", label: "Kael (Coordenador)" },
  { value: "raphael", label: "Raphael (Pós-entrada & Sucesso)" },
  { value: "luiz", label: "Luiz (Pós-entrada & Sucesso)" },
  { value: "vitor", label: "Vitor (Aquisição)" },
  { value: "cliente_dono", label: "Cliente Dono" },
  { value: "cliente_equipe", label: "Equipe do Cliente" },
  { value: "auditor", label: "Auditor (Leitura)" },
  { value: "sistema", label: "Sistema" },
];

export function NewTenantAndOnboardingPanel({
  tenants,
  brains,
  selectedTenantId,
  onSelectTenant,
  canEdit,
  onBootstrapUpdate,
  onToast,
  onError,
}: {
  tenants: Tenant[];
  brains: ClientBrain[];
  selectedTenantId: string;
  onSelectTenant: (id: string) => void;
  canEdit: boolean;
  onBootstrapUpdate: (b: InternalBootstrap) => void;
  onToast: (m: string) => void;
  onError: (m: string) => void;
}) {
  const [showNew, setShowNew] = useState(false);
  const [busy, setBusy] = useState<string | null>(null);
  const [newTenant, setNewTenant] = useState({
    nome: "",
    nicho: "pelicula" as Tenant["nicho"],
    cidade: "",
    plano: "operacao_1000" as Tenant["plano"],
    verbaAnuncioBrl: 0,
    siteUrl: "",
    whatsappDisplay: "",
  });

  const tenant = tenants.find((t) => t.id === selectedTenantId) || tenants[0];
  const brain = brains.find((b) => b.tenantId === tenant?.id);

  const [brainForm, setBrainForm] = useState({
    faixaPreco: brain?.faixaPreco || "",
    capacidadeDiaria: brain?.capacidadeDiaria || "",
    horarios: brain?.horarios || "",
    garantia: brain?.garantia || "",
    formaPagamento: brain?.formaPagamento || "",
    tomDeVoz: brain?.tomDeVoz || "",
    responsavelLeadQuente: brain?.responsavelLeadQuente || "",
    regrasComerciais: brain?.regrasComerciais || "",
    servicos: brain?.servicos.join("\n") || "",
    cidadesBairros: brain?.cidadesBairros.join("\n") || "",
    nuncaPrometer: brain?.nuncaPrometer.join("\n") || "",
  });

  useEffect(() => {
    if (!brain) return;
    setBrainForm({
      faixaPreco: brain.faixaPreco,
      capacidadeDiaria: brain.capacidadeDiaria,
      horarios: brain.horarios,
      garantia: brain.garantia,
      formaPagamento: brain.formaPagamento,
      tomDeVoz: brain.tomDeVoz,
      responsavelLeadQuente: brain.responsavelLeadQuente,
      regrasComerciais: brain.regrasComerciais,
      servicos: brain.servicos.join("\n"),
      cidadesBairros: brain.cidadesBairros.join("\n"),
      nuncaPrometer: brain.nuncaPrometer.join("\n"),
    });
  }, [brain?.tenantId, brain?.versao]);

  async function handleCreateTenant() {
    if (!newTenant.nome.trim() || !newTenant.cidade.trim()) return;
    setBusy("create-tenant");
    try {
      const res = await api.createTenant({
        ...newTenant,
        nome: newTenant.nome.trim(),
        cidade: newTenant.cidade.trim(),
        siteUrl: newTenant.siteUrl.trim() || undefined,
        whatsappDisplay: newTenant.whatsappDisplay.trim() || undefined,
      });
      onBootstrapUpdate(res.bootstrap as InternalBootstrap);
      onSelectTenant(res.id);
      setNewTenant({ nome: "", nicho: "pelicula", cidade: "", plano: "operacao_1000", verbaAnuncioBrl: 0, siteUrl: "", whatsappDisplay: "" });
      setShowNew(false);
      onToast("Novo cliente cadastrado com contrato, Cérebro v1 e página inicial!");
    } catch (err) {
      onError(err instanceof Error ? err.message : "Erro ao cadastrar cliente.");
    } finally {
      setBusy(null);
    }
  }

  async function handleStep(stepNum: number) {
    if (!tenant || !canEdit) return;
    setBusy(`step-${stepNum}`);
    try {
      const res = await api.updateOnboarding(tenant.id, stepNum);
      onBootstrapUpdate(res.bootstrap as InternalBootstrap);
      onToast(`Onboarding atualizado para ${stepNum}/12.`);
    } catch (err) {
      onError(err instanceof Error ? err.message : "Erro ao atualizar onboarding.");
    } finally {
      setBusy(null);
    }
  }

  async function handleSaveBrain() {
    if (!tenant || !canEdit) return;
    setBusy("save-brain");
    try {
      const splitLines = (s: string) => s.split("\n").map((l) => l.trim()).filter(Boolean);
      const res = await api.updateBrain(tenant.id, {
        faixaPreco: brainForm.faixaPreco,
        capacidadeDiaria: brainForm.capacidadeDiaria,
        horarios: brainForm.horarios,
        garantia: brainForm.garantia,
        formaPagamento: brainForm.formaPagamento,
        tomDeVoz: brainForm.tomDeVoz,
        responsavelLeadQuente: brainForm.responsavelLeadQuente,
        regrasComerciais: brainForm.regrasComerciais,
        servicos: splitLines(brainForm.servicos),
        cidadesBairros: splitLines(brainForm.cidadesBairros),
        nuncaPrometer: splitLines(brainForm.nuncaPrometer),
        motivo: "Edição interna pelo Cockpit Nyroh",
      });
      onBootstrapUpdate(res.bootstrap as InternalBootstrap);
      onToast("Cérebro do Cliente atualizado e versionado!");
    } catch (err) {
      onError(err instanceof Error ? err.message : "Erro ao salvar Cérebro.");
    } finally {
      setBusy(null);
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap gap-1 rounded-lg border border-[#E2E5E9] bg-white p-1">
          {tenants.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => onSelectTenant(t.id)}
              className={`rounded-md px-3 py-1 text-xs font-medium ${
                t.id === tenant?.id ? "bg-[#11161A] text-white" : "text-[#4B5563] hover:bg-[#F4F5F7]"
              }`}
            >
              {t.nome}
            </button>
          ))}
        </div>
        {canEdit && (
          <button
            type="button"
            onClick={() => setShowNew((v) => !v)}
            className="inline-flex items-center gap-1.5 rounded-lg bg-[#11161A] px-3.5 py-2 text-xs font-medium text-white hover:bg-[#232B33]"
          >
            <Plus className="h-3.5 w-3.5" /> Novo cliente
          </button>
        )}
      </div>

      {showNew && canEdit && (
        <div className="rounded-xl border border-[#DCE0E6] bg-white p-5 space-y-3">
          <h3 className="font-display text-sm font-semibold">Cadastrar novo cliente no onboarding</h3>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
            <input
              value={newTenant.nome}
              onChange={(e) => setNewTenant((p) => ({ ...p, nome: e.target.value }))}
              placeholder="Nome da empresa"
              className="rounded-lg border border-[#D4D8DF] px-3 py-2 text-xs"
            />
            <input
              value={newTenant.cidade}
              onChange={(e) => setNewTenant((p) => ({ ...p, cidade: e.target.value }))}
              placeholder="Cidade / UF"
              className="rounded-lg border border-[#D4D8DF] px-3 py-2 text-xs"
            />
            <select
              value={newTenant.nicho}
              onChange={(e) => setNewTenant((p) => ({ ...p, nicho: e.target.value as Tenant["nicho"] }))}
              className="rounded-lg border border-[#D4D8DF] bg-white px-3 py-2 text-xs"
            >
              <option value="pelicula">Película</option>
              <option value="refrigeracao">Refrigeração</option>
              <option value="beleza">Beleza</option>
            </select>
            <select
              value={newTenant.plano}
              onChange={(e) => setNewTenant((p) => ({ ...p, plano: e.target.value as Tenant["plano"] }))}
              className="rounded-lg border border-[#D4D8DF] bg-white px-3 py-2 text-xs"
            >
              <option value="operacao_1000">Operação R$ 1.000/mês</option>
              <option value="downsell_380">Entrada R$ 380, pagamento único</option>
            </select>
            <input
              type="number"
              min={0}
              value={newTenant.verbaAnuncioBrl}
              onChange={(e) => setNewTenant((p) => ({ ...p, verbaAnuncioBrl: Number(e.target.value) || 0 }))}
              placeholder="Verba mensal de anúncio (R$)"
              className="rounded-lg border border-[#D4D8DF] px-3 py-2 text-xs"
            />
            <input
              value={newTenant.whatsappDisplay}
              onChange={(e) => setNewTenant((p) => ({ ...p, whatsappDisplay: e.target.value }))}
              placeholder="WhatsApp comercial"
              className="rounded-lg border border-[#D4D8DF] px-3 py-2 text-xs"
            />
          </div>
          <div className="flex gap-2">
            <button
              type="button"
              disabled={busy === "create-tenant" || !newTenant.nome.trim() || !newTenant.cidade.trim()}
              onClick={handleCreateTenant}
              className="rounded-lg bg-[#11161A] px-4 py-1.5 text-xs font-medium text-white disabled:opacity-50"
            >
              Criar cliente
            </button>
            <button
              type="button"
              onClick={() => setShowNew(false)}
              className="rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs"
            >
              Cancelar
            </button>
          </div>
        </div>
      )}

      {tenant && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          {/* 12-Step Clickable Onboarding Checklist */}
          <div className="rounded-xl border border-[#E2E5E9] bg-white p-5 lg:col-span-5">
            <div className="flex items-center justify-between gap-2">
              <h3 className="font-display text-sm font-semibold">Onboarding · {tenant.nome}</h3>
              <span className="text-xs font-semibold tabular-nums text-[#1D6F4B]">{tenant.etapaOnboarding}/12</span>
            </div>
            <p className="mt-0.5 text-xs text-[#64707D]">Clique na etapa para atualizar o avanço real.</p>
            <div className="mt-3 space-y-1.5">
              {ONBOARDING_STEPS.map((label, idx) => {
                const num = idx + 1;
                const done = num <= tenant.etapaOnboarding;
                return (
                  <button
                    key={label}
                    type="button"
                    disabled={!canEdit || busy === `step-${num}`}
                    onClick={() => handleStep(num)}
                    className={`flex w-full items-center gap-2 rounded-lg px-2.5 py-1.5 text-left text-xs transition ${
                      done ? "bg-[#ECF7F1] text-[#1D6F4B]" : "bg-[#FAFAFB] text-[#4B5563] hover:bg-[#F1F3F5]"
                    }`}
                  >
                    {done ? <CheckSquare className="h-3.5 w-3.5 shrink-0" /> : <Square className="h-3.5 w-3.5 shrink-0" />}
                    <span><strong>{num}.</strong> {label}</span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Full Client Brain Editor inside Cockpit */}
          <div className="rounded-xl border border-[#E2E5E9] bg-white p-5 lg:col-span-7 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h3 className="font-display text-sm font-semibold">
                  Cérebro do Cliente (v{brain?.versao || 1})
                </h3>
                <p className="text-xs text-[#64707D]">Toda edição fica no histórico, com quem mudou.</p>
              </div>
              {canEdit && (
                <button
                  type="button"
                  disabled={busy === "save-brain"}
                  onClick={handleSaveBrain}
                  className="rounded-lg bg-[#11161A] px-3.5 py-1.5 text-xs font-medium text-white"
                >
                  Salvar Cérebro
                </button>
              )}
            </div>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 text-xs">
              <div>
                <label className="font-medium text-[#374151]">Faixa de preço</label>
                <input disabled={!canEdit} value={brainForm.faixaPreco} onChange={(e) => setBrainForm((p) => ({ ...p, faixaPreco: e.target.value }))} className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-2.5 py-1.5" />
              </div>
              <div>
                <label className="font-medium text-[#374151]">Capacidade diária</label>
                <input disabled={!canEdit} value={brainForm.capacidadeDiaria} onChange={(e) => setBrainForm((p) => ({ ...p, capacidadeDiaria: e.target.value }))} className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-2.5 py-1.5" />
              </div>
              <div>
                <label className="font-medium text-[#374151]">Horários</label>
                <input disabled={!canEdit} value={brainForm.horarios} onChange={(e) => setBrainForm((p) => ({ ...p, horarios: e.target.value }))} className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-2.5 py-1.5" />
              </div>
              <div>
                <label className="font-medium text-[#374151]">Quem assume lead quente</label>
                <input disabled={!canEdit} value={brainForm.responsavelLeadQuente} onChange={(e) => setBrainForm((p) => ({ ...p, responsavelLeadQuente: e.target.value }))} className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-2.5 py-1.5" />
              </div>
              <div className="sm:col-span-2">
                <label className="font-medium text-[#374151]">Garantia e regras comerciais</label>
                <input disabled={!canEdit} value={brainForm.garantia} onChange={(e) => setBrainForm((p) => ({ ...p, garantia: e.target.value }))} className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-2.5 py-1.5" />
              </div>
              <div>
                <label className="font-medium text-[#374151]">Serviços (1 por linha)</label>
                <textarea rows={3} disabled={!canEdit} value={brainForm.servicos} onChange={(e) => setBrainForm((p) => ({ ...p, servicos: e.target.value }))} className="mt-1 w-full rounded-lg border border-[#D4D8DF] p-2" />
              </div>
              <div>
                <label className="font-medium text-[#9E2A22]">Nunca prometer (1 por linha)</label>
                <textarea rows={3} disabled={!canEdit} value={brainForm.nuncaPrometer} onChange={(e) => setBrainForm((p) => ({ ...p, nuncaPrometer: e.target.value }))} className="mt-1 w-full rounded-lg border border-[#F0CBC6] bg-[#FDF9F8] p-2" />
              </div>
              <div className="sm:col-span-2">
                <label className="font-medium text-[#374151]">Tom de voz</label>
                <input disabled={!canEdit} value={brainForm.tomDeVoz} onChange={(e) => setBrainForm((p) => ({ ...p, tomDeVoz: e.target.value }))} className="mt-1 w-full rounded-lg border border-[#D4D8DF] px-2.5 py-1.5" />
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export function UsersManagementPanel({
  users,
  tenants,
  currentUserId,
  canManage,
  onBootstrapUpdate,
  onToast,
  onError,
}: {
  users: UserAccount[];
  tenants: Tenant[];
  currentUserId: string;
  canManage: boolean;
  onBootstrapUpdate: (b: InternalBootstrap) => void;
  onToast: (m: string) => void;
  onError: (m: string) => void;
}) {
  const [email, setEmail] = useState("");
  const [nome, setNome] = useState("");
  const [role, setRole] = useState<RoleId>("cliente_equipe");
  const [tenantId, setTenantId] = useState<string>(tenants[0]?.id || "");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState<string | null>(null);

  const isClientRoleSelected = role === "cliente_dono" || role === "cliente_equipe";

  async function handleCreate() {
    setBusy("create-user");
    try {
      const res = await api.createUser({
        email,
        nome,
        role,
        tenantId: isClientRoleSelected ? tenantId : null,
        password,
      });
      onBootstrapUpdate(res.bootstrap as InternalBootstrap);
      setEmail("");
      setNome("");
      setPassword("");
      onToast("Usuário criado.");
    } catch (err) {
      onError(err instanceof Error ? err.message : "Erro ao criar usuário.");
    } finally {
      setBusy(null);
    }
  }

  const [codigo, setCodigo] = useState<{ nome: string; codigo: string; validadeMin: number } | null>(null);
  async function gerarCodigo(u: UserAccount) {
    setBusy(u.id);
    try {
      setCodigo({ nome: u.nome, ...(await api.codigoRecuperacao(u.id, false)) });
    } catch (err) {
      onError(err instanceof Error ? err.message : "O código não foi criado.");
    } finally {
      setBusy(null);
    }
  }

  async function toggleActive(u: UserAccount) {
    setBusy(u.id);
    try {
      const res = await api.setUserActive(u.id, !u.ativo);
      onBootstrapUpdate(res.bootstrap as InternalBootstrap);
      onToast(u.ativo ? "Conta desativada." : "Conta reativada.");
    } catch (err) {
      onError(err instanceof Error ? err.message : "Erro ao alterar status.");
    } finally {
      setBusy(null);
    }
  }

  return (
    <div className="rounded-xl border border-[#E2E5E9] bg-white p-5 space-y-4">
      <div>
        <h3 className="font-display text-base font-semibold">Pessoas e acessos</h3>
        <p className="text-xs text-[#64707D]">Apenas Thomas cria ou desativa contas. Papéis de cliente ficam travados na própria empresa.</p>
      </div>

      {canManage && (
        <div className="grid grid-cols-1 gap-2 rounded-lg border border-[#ECEEF1] bg-[#FAFAFB] p-3.5 sm:grid-cols-6">
          <input value={nome} onChange={(e) => setNome(e.target.value)} placeholder="Nome completo" className="rounded-lg border border-[#D4D8DF] bg-white px-2.5 py-1.5 text-xs" />
          <input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="E-mail" className="rounded-lg border border-[#D4D8DF] bg-white px-2.5 py-1.5 text-xs" />
          <select value={role} onChange={(e) => setRole(e.target.value as RoleId)} className="rounded-lg border border-[#D4D8DF] bg-white px-2.5 py-1.5 text-xs">
            {ROLE_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
          {isClientRoleSelected ? (
            <select value={tenantId} onChange={(e) => setTenantId(e.target.value)} className="rounded-lg border border-[#D4D8DF] bg-white px-2.5 py-1.5 text-xs">
              {tenants.map((t) => (
                <option key={t.id} value={t.id}>{t.nome}</option>
              ))}
            </select>
          ) : (
            <div className="flex items-center px-2 text-[11px] text-[#64707D]">Acesso interno</div>
          )}
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Senha (12 ou mais letras)" className="rounded-lg border border-[#D4D8DF] bg-white px-2.5 py-1.5 text-xs" />
          <button
            type="button"
            disabled={busy === "create-user" || !email || !nome || password.length < 12}
            onClick={handleCreate}
            className="inline-flex items-center justify-center gap-1 rounded-lg bg-[#11161A] px-3 py-1.5 text-xs font-medium text-white disabled:opacity-50"
          >
            <UserPlus className="h-3.5 w-3.5" /> Criar
          </button>
        </div>
      )}

      {codigo && (
        <div className="rounded-lg bg-[#FFFBEB] p-3.5 text-xs text-[#8A5A00]">
          Código de {codigo.nome}: <strong className="break-all font-mono text-[#11161A]">{codigo.codigo}</strong>. Vale {codigo.validadeMin} minutos e não aparece de novo. Entregue só para a pessoa.
          <button type="button" onClick={() => setCodigo(null)} className="ml-2 font-medium underline">Já anotei</button>
        </div>
      )}
      <div className="divide-y divide-[#ECEEF1] text-xs">
        {users.map((u) => (
          <div key={u.id} className="flex flex-wrap items-center justify-between gap-2 py-2.5">
            <div>
              <p className="font-semibold text-[#11161A]">
                {u.nome} <span className="font-normal text-[#64707D]">· {u.email}</span>
              </p>
              <p className="text-[#64707D]">
                Papel: <strong>{u.role}</strong> · Empresa: {u.tenantId || "Nyroh interno"} · Último login: {formatDateTime(u.ultimoLoginEm)}
              </p>
            </div>
            {canManage && u.id !== currentUserId ? (
              <div className="flex gap-2">
              {u.ativo && <button type="button" disabled={busy === u.id} onClick={() => gerarCodigo(u)} className="rounded border border-[#D4D8DF] px-2.5 py-1 text-[11px] font-medium">Código para nova senha</button>}
              <button
                type="button"
                disabled={busy === u.id}
                onClick={() => toggleActive(u)}
                className={`rounded border px-2.5 py-1 text-[11px] font-medium ${
                  u.ativo ? "border-[#F0CBC6] text-[#9E2A22]" : "border-[#BFE3CE] text-[#1D6F4B]"
                }`}
              >
                {u.ativo ? "Desativar" : "Reativar"}
              </button>
              </div>
            ) : (
              <span className={u.ativo ? "text-[#1D6F4B]" : "text-[#9E2A22]"}>{u.ativo ? "ativo" : "inativo"}</span>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export function NicheBrainsPanel({ nicheBrains }: { nicheBrains: NicheBrain[] }) {
  return (
    <div className="rounded-2xl border border-[#E2E5E9] bg-white p-5 space-y-3">
      <div>
        <h3 className="font-display text-base font-semibold text-[#11161A]">Cérebro do Nicho (inteligência anônima)</h3>
        <p className="text-xs text-[#64707D]">Padrões agregados sem expor dado privado entre clientes.</p>
      </div>
      <div className="grid grid-cols-1 gap-3 lg:grid-cols-3">
        {nicheBrains.map((nb) => (
          <div key={nb.nicho} className="rounded-xl border border-[#ECEEF1] bg-[#FCFCFD] p-4 text-xs space-y-2">
            <p className="font-display text-sm font-semibold text-[#11161A]">{nb.titulo}</p>
            <p className="text-[#64707D] tabular-nums">
              Amostra: {nb.clientesAmostra} · CPL médio: {formatBrl(nb.cplQualificadoMedioBrl)} · SLA ideal: {nb.taxaRespostaIdealMin} min
            </p>
            <p className="text-[#374151]"><strong>Sazonalidade:</strong> {nb.sazonalidade}</p>
            <div>
              <strong className="text-[#374151]">Criativos vencedores:</strong>
              <ul className="mt-0.5 list-disc pl-4 text-[#4B5563]">
                {nb.criativosVencedores.map((c) => (
                  <li key={c}>{c}</li>
                ))}
              </ul>
            </div>
            <div>
              <strong className="text-[#374151]">Objeções recorrentes:</strong>
              <p className="text-[#4B5563]">{nb.objecoesRecorrentes.join(" · ")}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function VitorAcquisitionPanel({
  integrations,
  onLogout,
}: {
  integrations: IntegrationAdapter[];
  onLogout: () => void;
}) {
  const datastorm = integrations.find((i) => i.provider === "datastorm");
  return (
    <div className="min-h-screen bg-[#F6F7F8] text-[#11161A]">
      <header className="border-b border-[#E2E5E9] bg-white px-6 py-3">
        <div className="mx-auto flex max-w-5xl items-center justify-between">
          <div>
            <p className="font-display text-sm font-semibold">Nyroh · Aquisição (Vitor)</p>
            <p className="text-xs text-[#64707D]">Área isolada: prospecção interna sem acesso a financeiro, agentes ou scripts.</p>
          </div>
          <button
            type="button"
            onClick={onLogout}
            className="rounded-lg border border-[#D4D8DF] px-3 py-1.5 text-xs font-medium hover:bg-[#F6F7F8]"
          >
            Sair
          </button>
        </div>
      </header>
      <main className="mx-auto max-w-5xl space-y-6 px-6 py-8">
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div className="rounded-xl border border-[#E2E5E9] bg-white p-5">
            <p className="text-xs text-[#64707D]">DataStorm (uso interno Nyroh)</p>
            <p className="mt-1 text-sm font-semibold text-[#8A5A00]">
              {datastorm?.status.replace(/_/g, " ") || "pendente externa"}
            </p>
            <p className="mt-1 text-xs text-[#64707D]">
              {datastorm?.proximoPasso || "Aguardando credenciais oficiais de aquisição interna."}
            </p>
          </div>
        </div>
        <div className="rounded-xl border border-[#E2E5E9] bg-white p-5 text-xs text-[#4B5563] space-y-2">
          <h2 className="font-display text-sm font-semibold text-[#11161A]">Regras do papel Aquisição</h2>
          <p>• Prospecção e disparo ocorrem somente quando autorizados por Thomas.</p>
          <p>• DataStorm é estritamente separado da operação dos clientes da Nyroh.</p>
          <p>• Sem acesso a margens internas, custos de IA, scripts ou aprovação de verba.</p>
        </div>
      </main>
    </div>
  );
}
