-- Registro da carga automática do D1 (cloudflare/biblioteca/carga/carregar-d1.mjs).
-- O script cria a tabela sozinho na primeira carga; este arquivo só documenta o esquema.
-- chave 'commit' = último commit do main carregado por inteiro no D1.
CREATE TABLE IF NOT EXISTS carga_d1 (
  chave          TEXT PRIMARY KEY,
  valor          TEXT NOT NULL,
  atualizado_em  TEXT NOT NULL DEFAULT (datetime('now'))
);
