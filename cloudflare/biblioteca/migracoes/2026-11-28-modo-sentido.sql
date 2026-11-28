-- Lacunas da busca por sentido: a regra CHECK de buscas_sem_resultado só aceitava
-- 'simples' e 'avancado'. O SQLite não altera CHECK; a tabela é refeita com os dados.
-- Sem esta migração, a busca por sentido funciona, mas as buscas dela sem resultado não são gravadas.
-- Aplicar uma vez com:
--   npx wrangler d1 execute legislacao-ambiental --remote --file cloudflare/biblioteca/migracoes/2026-11-28-modo-sentido.sql

CREATE TABLE buscas_sem_resultado_nova (
  id                INTEGER PRIMARY KEY AUTOINCREMENT,
  termo_normalizado TEXT    NOT NULL,
  termo_original    TEXT    NOT NULL,
  modo              TEXT    NOT NULL CHECK (modo IN ('simples', 'avancado', 'sentido')),
  filtros           TEXT    NOT NULL DEFAULT '{}',
  ocorrencias       INTEGER NOT NULL DEFAULT 1,
  primeira_vez      TEXT    NOT NULL DEFAULT (datetime('now')),
  ultima_vez        TEXT    NOT NULL DEFAULT (datetime('now')),
  status            TEXT    NOT NULL DEFAULT 'pendente'
                            CHECK (status IN ('pendente', 'resolvido', 'ignorar')),
  observacao        TEXT,
  UNIQUE (termo_normalizado, modo)
);

INSERT INTO buscas_sem_resultado_nova
  (id, termo_normalizado, termo_original, modo, filtros, ocorrencias, primeira_vez, ultima_vez, status, observacao)
  SELECT id, termo_normalizado, termo_original, modo, filtros, ocorrencias, primeira_vez, ultima_vez, status, observacao
  FROM buscas_sem_resultado;

DROP TABLE buscas_sem_resultado;
ALTER TABLE buscas_sem_resultado_nova RENAME TO buscas_sem_resultado;

CREATE INDEX IF NOT EXISTS idx_buscas_sem_resultado_status
  ON buscas_sem_resultado (status, ocorrencias DESC);
