-- Banco proprio de Gestor de Onboarding. Migracao aditiva, backup antes.
CREATE TABLE IF NOT EXISTS itens (id TEXT PRIMARY KEY, estado TEXT, dono TEXT, criado_em TEXT, prova TEXT);
CREATE TABLE IF NOT EXISTS decisoes (id TEXT PRIMARY KEY, item_id TEXT, decisao TEXT, aprovador TEXT, quando TEXT);
