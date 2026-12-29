// Testes da carga do D1 (cloudflare/biblioteca/carga/carregar-d1.mjs).
// Roda contra um SQLite em memória com o mesmo esquema do D1 (FTS5 e gatilhos).
// Uso: npm ci --prefix cloudflare/biblioteca/carga && node --test testes/carga-d1.test.mjs

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DatabaseSync } from 'node:sqlite';
import { mkdtempSync, mkdirSync, copyFileSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { executar, lerNorma, planejar } from '../cloudflare/biblioteca/carga/carregar-d1.mjs';
import { gravarNorma } from '../cloudflare/biblioteca/carga/lib/sql.mjs';

const RAIZ = join(dirname(fileURLToPath(import.meta.url)), '..');

const ESQUEMA = `
CREATE TABLE legislacoes (
  id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL, ementa TEXT, slug TEXT, arquivo TEXT,
  categoria TEXT, data_publicacao TEXT, situacao TEXT DEFAULT 'vigente',
  created_at TEXT DEFAULT CURRENT_TIMESTAMP, tipo_norma TEXT, esfera TEXT, ano INTEGER,
  revogado INTEGER DEFAULT 0, tags TEXT, orgao TEXT, uf TEXT, apelido TEXT, atividades TEXT, tipo_slug TEXT);
CREATE TABLE dispositivos (
  id INTEGER PRIMARY KEY AUTOINCREMENT, legislacao_id INTEGER NOT NULL, tipo TEXT, rotulo TEXT,
  texto TEXT NOT NULL, estrutura TEXT, id_html TEXT, revogado INTEGER DEFAULT 0, ordem INTEGER,
  FOREIGN KEY (legislacao_id) REFERENCES legislacoes(id) ON DELETE CASCADE);
CREATE VIRTUAL TABLE dispositivos_fts USING fts5(rotulo, texto, content='dispositivos',
  content_rowid='id', tokenize='unicode61 remove_diacritics 1');
CREATE TRIGGER dispositivos_fts_ai AFTER INSERT ON dispositivos BEGIN
  INSERT INTO dispositivos_fts(rowid, rotulo, texto) VALUES (new.id, new.rotulo, new.texto); END;
CREATE TRIGGER dispositivos_fts_ad AFTER DELETE ON dispositivos BEGIN
  INSERT INTO dispositivos_fts(dispositivos_fts, rowid, rotulo, texto) VALUES ('delete', old.id, old.rotulo, old.texto); END;
`;

/** Cliente com a mesma interface do REST, sobre SQLite; `falhar` simula erro numa norma. */
function clienteSqlite(db, { falhar = null } = {}) {
  return {
    async consultar(sql, params = []) {
      return db.prepare(sql).all(...params);
    },
    async lote(comandos) {
      if (falhar && comandos.some((c) => c.params.includes(falhar))) throw new Error('falha simulada');
      db.exec('BEGIN');
      try {
        for (const c of comandos) db.prepare(c.sql).run(...c.params);
        db.exec('COMMIT');
      } catch (err) {
        db.exec('ROLLBACK');
        throw err;
      }
    }
  };
}

function novoBanco() {
  const db = new DatabaseSync(':memory:');
  db.exec('PRAGMA foreign_keys = ON;');
  db.exec(ESQUEMA);
  return db;
}

const git = (repo, ...a) => execFileSync('git', ['-C', repo, ...a], { encoding: 'utf8' }).trim();

// lei-federal-6938-1981 é vigente e tem a tag de controle `revogado` (o caso que a carga manual errava)
const NORMAS = ['lei-federal-6938-1981', 'resolucao-conama-375-2006', 'resolucao-conama-385-2006'];

function repoDeTeste() {
  const repo = mkdtempSync(join(tmpdir(), 'carga-d1-'));
  mkdirSync(join(repo, 'html'));
  mkdirSync(join(repo, 'normas'));
  for (const s of NORMAS) {
    copyFileSync(join(RAIZ, 'html', `${s}.html`), join(repo, 'html', `${s}.html`));
    copyFileSync(join(RAIZ, 'normas', `${s}.md`), join(repo, 'normas', `${s}.md`));
  }
  writeFileSync(join(repo, 'html', 'index.html'), '<html></html>');
  git(repo, 'init', '-q');
  git(repo, '-c', 'user.name=t', '-c', 'user.email=t@t', 'add', '.');
  git(repo, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'inicial');
  return repo;
}

const commit = (repo, msg) => {
  git(repo, 'add', '-A');
  git(repo, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', msg);
};
const silencio = () => {};

test('primeira carga grava as normas que faltam e o commit', async () => {
  const repo = repoDeTeste();
  const db = novoBanco();
  const { falhas, head } = await executar({ repo }, { cliente: clienteSqlite(db), log: silencio });
  assert.equal(falhas, 0);

  const linhas = db.prepare('SELECT slug, revogado, situacao FROM legislacoes ORDER BY slug').all();
  assert.deepEqual(linhas.map((l) => l.slug), NORMAS);
  for (const l of linhas) {
    assert.equal(l.revogado, l.situacao === 'revogada' ? 1 : 0, `${l.slug}: revogado vem da situacao`);
  }
  for (const s of NORMAS) {
    const n = db.prepare('SELECT count(*) n FROM dispositivos d JOIN legislacoes l ON l.id = d.legislacao_id WHERE l.slug = ?').get(s).n;
    assert.equal(n, (await lerNorma(repo, s)).dispositivos.length, s);
  }
  assert.equal(db.prepare("SELECT valor FROM carga_d1 WHERE chave = 'commit'").get().valor, head);
  rmSync(repo, { recursive: true, force: true });
});

test('carga seguinte troca as alteradas, apaga as removidas e trata a renomeação', async () => {
  const repo = repoDeTeste();
  const db = novoBanco();
  await executar({ repo }, { cliente: clienteSqlite(db), log: silencio });
  const idAntigo = db.prepare("SELECT id FROM legislacoes WHERE slug = 'resolucao-conama-385-2006'").get().id;

  // altera a 385, remove a 375 e renomeia a 6938
  const md385 = join(repo, 'normas', 'resolucao-conama-385-2006.md');
  writeFileSync(md385, readFileSync(md385, 'utf8').replace(/^apelido:.*$/m, '').replace(/^(norma: .*)$/m, '$1\napelido: "Teste"'));
  rmSync(join(repo, 'normas', 'resolucao-conama-375-2006.md'));
  rmSync(join(repo, 'html', 'resolucao-conama-375-2006.html'));
  const novo = 'lei-federal-6938-1981-renomeada';
  git(repo, 'mv', 'normas/lei-federal-6938-1981.md', `normas/${novo}.md`);
  git(repo, 'mv', 'html/lei-federal-6938-1981.html', `html/${novo}.html`);
  const mdNovo = join(repo, 'normas', `${novo}.md`);
  writeFileSync(mdNovo, readFileSync(mdNovo, 'utf8').replace(/^arquivo: .*$/m, `arquivo: ${novo}`));
  writeFileSync(join(repo, 'html', 'index.html'), '<html>mudou</html>');
  commit(repo, 'mudancas');

  const r = await executar({ repo }, { cliente: clienteSqlite(db), log: silencio });
  assert.equal(r.falhas, 0);
  assert.deepEqual(r.plano.carregar, [novo, 'resolucao-conama-385-2006']);
  assert.deepEqual(r.plano.apagar, ['lei-federal-6938-1981', 'resolucao-conama-375-2006']);

  const slugs = db.prepare('SELECT slug FROM legislacoes ORDER BY slug').all().map((l) => l.slug);
  assert.deepEqual(slugs, [novo, 'resolucao-conama-385-2006']);
  const l385 = db.prepare("SELECT id, apelido FROM legislacoes WHERE slug = 'resolucao-conama-385-2006'").get();
  assert.equal(l385.apelido, 'Teste');
  assert.notEqual(l385.id, idAntigo);
  assert.equal(db.prepare('SELECT count(*) n FROM dispositivos WHERE legislacao_id NOT IN (SELECT id FROM legislacoes)').get().n, 0);
  // o índice FTS acompanha (gatilhos)
  const fts = db.prepare("SELECT count(*) n FROM dispositivos_fts WHERE dispositivos_fts MATCH 'agroindustria'").get().n;
  assert.ok(fts > 0);
  assert.equal(db.prepare('SELECT count(*) n FROM dispositivos_fts').get().n,
    db.prepare('SELECT count(*) n FROM dispositivos').get().n);

  // sem mudança: nada a fazer
  const r2 = await executar({ repo }, { cliente: clienteSqlite(db), log: silencio });
  assert.equal(r2.plano.carregar.length + r2.plano.apagar.length, 0);
  rmSync(repo, { recursive: true, force: true });
});

test('falha numa norma não avança o commit, e a rodada seguinte refaz', async () => {
  const repo = repoDeTeste();
  const db = novoBanco();
  await executar({ repo }, { cliente: clienteSqlite(db), log: silencio });
  const primeiro = db.prepare("SELECT valor FROM carga_d1").get().valor;

  const md = join(repo, 'normas', 'resolucao-conama-385-2006.md');
  writeFileSync(md, readFileSync(md, 'utf8') + '\n');
  commit(repo, 'altera 385');

  const r = await executar({ repo }, { cliente: clienteSqlite(db, { falhar: 'resolucao-conama-385-2006' }), log: silencio });
  assert.equal(r.falhas, 1);
  assert.equal(db.prepare("SELECT valor FROM carga_d1").get().valor, primeiro);

  const r2 = await executar({ repo }, { cliente: clienteSqlite(db), log: silencio });
  assert.equal(r2.falhas, 0);
  assert.deepEqual(r2.plano.carregar, ['resolucao-conama-385-2006']);
  assert.equal(db.prepare("SELECT valor FROM carga_d1").get().valor, r2.head);
  rmSync(repo, { recursive: true, force: true });
});

test('dry-run não grava nada', async () => {
  const repo = repoDeTeste();
  const db = novoBanco();
  const r = await executar({ repo, dryRun: true }, { cliente: clienteSqlite(db), log: silencio });
  assert.equal(r.plano.carregar.length, NORMAS.length);
  assert.equal(db.prepare('SELECT count(*) n FROM legislacoes').get().n, 0);
  assert.equal(db.prepare("SELECT count(*) n FROM sqlite_master WHERE name = 'carga_d1'").get().n, 0);
  rmSync(repo, { recursive: true, force: true });
});

test('norma no D1 fora da base só é apagada se o .md sair no diff', () => {
  const p = planejar({
    base: new Set(['a', 'b']),
    tocadas: { html: new Set(['index', 'a']), md: new Set(['c']) },
    slugsD1: new Set(['a', 'c', 'rdc-x-coment']),
    todas: false,
    slugs: null
  });
  assert.deepEqual(p.carregar, ['a', 'b']);
  assert.deepEqual(p.apagar, ['c']);
  assert.deepEqual(p.sobrando, ['rdc-x-coment']);
});

test('norma grande vai em fatias que cabem nos limites do D1', () => {
  const dispositivos = Array.from({ length: 3000 }, (_, i) => ({
    tipo: 'caput', rotulo: `Art. ${i}`, texto: 'x'.repeat(1500), estrutura: null,
    id_html: `art${i}`, revogado: 0, ordem: i
  }));
  const reqs = gravarNorma({ slug: 's', nome: 'n', dispositivos });
  for (const req of reqs) {
    for (const c of req) {
      assert.ok(c.sql.length < 100_000);
      for (const p of c.params) if (typeof p === 'string') assert.ok(Buffer.byteLength(p) < 2_000_000);
    }
  }
  const total = reqs.flat().filter((c) => c.sql.includes('json_each'))
    .reduce((s, c) => s + JSON.parse(c.params[1]).length, 0);
  assert.equal(total, 3000);
  assert.ok(reqs[0][0].sql.startsWith('DELETE'));
});

test('sem carga registrada, confere com o D1 e recarrega só as diferentes', async () => {
  const repo = repoDeTeste();
  const db = novoBanco();
  await executar({ repo }, { cliente: clienteSqlite(db), log: silencio });
  db.exec('DELETE FROM carga_d1');
  db.exec("UPDATE legislacoes SET tags = 'mexida' WHERE slug = 'resolucao-conama-385-2006'");
  const r = await executar({ repo }, { cliente: clienteSqlite(db), log: silencio });
  assert.deepEqual(r.plano.carregar, ['resolucao-conama-385-2006']);
  // com a carga registrada, não confere de novo
  const r2 = await executar({ repo }, { cliente: clienteSqlite(db), log: silencio });
  assert.deepEqual(r2.plano.carregar, []);
  rmSync(repo, { recursive: true, force: true });
});

test('MathML usa alttext linear na busca sem colar termos da fração', async () => {
  const { parseNorma } = await import('../cloudflare/biblioteca/carga/lib/parser.mjs');
  const html = '<title>Teste</title><main><details class="art" id="art1"><summary>Art. 1º</summary><div class="corpo"><div class="cpt"><p>Antes <math alttext="CECR = (vazão do efluente) / (vazão de referência) × 100"><mfrac><mi>efluente</mi><mi>vazão</mi></mfrac></math>; outra <math alttext="x &lt; 10"><mi>x</mi><mo>&lt;</mo><mn>10</mn></math>.</p></div></div></details></main>';
  assert.equal(parseNorma(html, 'teste').dispositivos.find(d => d.id_html === 'art1').texto,
    'Antes CECR = (vazão do efluente) / (vazão de referência) × 100; outra x < 10.');
});
