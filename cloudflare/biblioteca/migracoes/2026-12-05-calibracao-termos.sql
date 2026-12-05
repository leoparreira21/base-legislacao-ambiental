-- Calibração de termos (Leo, 05/12/2026). O Worker cria as tabelas sozinho (CREATE TABLE IF NOT
-- EXISTS) na primeira chamada; esta migração só documenta o formato.
-- vetores_termos: vetor de cada termo do vocabulário (/sentido/config.json), mantido pelo cron,
-- normalizado e quantizado em 8 bits, em base64.
CREATE TABLE IF NOT EXISTS vetores_termos (
  termo          TEXT PRIMARY KEY,
  vetor          TEXT NOT NULL,
  atualizado_em  TEXT NOT NULL DEFAULT (datetime('now'))
);
-- julgamentos_termos: respostas de Leo no painel "Calibrar termos" da biblioteca.
-- relacao: equivalente | geral_especifico | parecido | sem_relacao; faixa: alta | media | baixa.
CREATE TABLE IF NOT EXISTS julgamentos_termos (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  criado_em  TEXT NOT NULL DEFAULT (datetime('now')),
  pergunta   TEXT NOT NULL,
  modo       TEXT NOT NULL,
  termo      TEXT NOT NULL,
  nota       REAL,
  faixa      TEXT,
  relacao    TEXT NOT NULL
);
