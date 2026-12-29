import test from 'node:test';
import assert from 'node:assert/strict';
import { DatabaseSync } from 'node:sqlite';
import worker from '../cloudflare/biblioteca/worker.mjs';
import { LIMITE_DIARIO, SISTEMA_ASPECTOS, SISTEMA_TRIAGEM, diaDeHoje, intercalar, lerAspectos, lerJulgamento, ordenar, pontuar, reservarConsulta } from '../cloudflare/biblioteca/vetorizada.mjs';

// D1 de mentira sobre SQLite de verdade: as consultas SQL são executadas
function d1(db) {
  const exec = (sql, args) => ({
    async all() { return { results: db.prepare(sql).all(...args) }; },
    async first() { return db.prepare(sql).get(...args) ?? null; },
    async run() { return db.prepare(sql).run(...args); },
  });
  return { prepare: (sql) => ({ bind: (...args) => exec(sql, args), ...exec(sql, []) }) };
}

const NORMAS = [ // id, slug, situação, súmula, texto do art. 1º
  [1, 'residuos', 'vigente', 'Dispõe sobre resíduos', 'O gerador de resíduo perigoso apresenta o manifesto.'],
  [2, 'velha', 'revogada', 'Dispõe sobre resíduos', 'Resíduo perigoso, regra antiga.'],
  [3, 'auxiliar', 'vigente', 'Altera a norma de resíduos', 'Resíduo perigoso, alteração.'],
  [5, 'so-sumula', 'vigente', 'Política de resíduos', 'O manifesto do resíduo é obrigatório.'],
  [4, 'aeroporto', 'vigente', 'Dispõe sobre aeroportos', 'Regra da pista de pouso.'],
];
function banco() {
  const db = new DatabaseSync(':memory:');
  db.exec(`CREATE TABLE legislacoes (id INTEGER PRIMARY KEY, nome, slug, ementa, categoria, tipo_norma, esfera, ano, revogado, situacao);
    CREATE TABLE dispositivos (id INTEGER PRIMARY KEY, legislacao_id, tipo, rotulo, texto, estrutura, id_html, revogado, ordem);
    CREATE VIRTUAL TABLE dispositivos_fts USING fts5(texto, tokenize='unicode61 remove_diacritics 2');`);
  for (const [id, slug, situacao, ementa, texto] of NORMAS) {
    db.prepare("INSERT INTO legislacoes VALUES (?, ?, ?, ?, '', 'Lei', 'federal', 2020, 0, ?)").run(id, `Norma ${slug}`, slug, ementa, situacao);
    db.prepare("INSERT INTO dispositivos VALUES (?, ?, 'caput', 'Art. 1º', ?, '', 'art1_cpt', 0, 1)").run(id * 10, id, texto);
    db.prepare('INSERT INTO dispositivos_fts (rowid, texto) VALUES (?, ?)').run(id * 10, texto);
  }
  return db;
}
function ambiente({ julgar, triar = (nomes) => nomes.map((_, i) => i + 1).filter((n) => !nomes[n - 1].includes('aeroporto')).join(', ') || '0', db = banco() } = {}) {
  const pedidos = [];
  const env = {
    VETORIZADA_SENHA: 'senha com acentuação', DB: d1(db), pedidos, db,
    ASSETS: { async fetch(r) { return r.url.endsWith('/sentido/config.json') ? Response.json({ auxiliares: ['auxiliar'] }) : new Response('', { status: 404 }); } },
    VECTORIZE: { async query() { return { matches: [{ id: '10', score: 0.7 }] }; } },
    VECTORIZE_NORMAS: { async query() { return { matches: NORMAS.map(([id]) => ({ id: String(id), score: 0.6 })) }; } },
    AI: { async run(modelo, { text, messages }) {
      if (text) return { data: text.map(() => Array(1024).fill(0.03125)) };
      pedidos.push(messages);
      const sistema = messages[0].content;
      const nomes = [...messages[1].content.matchAll(/^\d+\. (.*)$/gm)].map((m) => m[1]);
      const content = sistema === SISTEMA_ASPECTOS ? 'Resíduo perigoso | manifesto de resíduo perigoso | resíduo perigoso ; manifesto'
        : sistema === SISTEMA_TRIAGEM ? triar(nomes)
        : (julgar ?? ((n) => n.map((_, i) => `${i + 1}|A|2|a|Gera resíduo perigoso.`).join('\n')))(nomes);
      return { choices: [{ message: { content } }], usage: { prompt_tokens: 1000, completion_tokens: 100 } };
    } },
  };
  return env;
}
const CASO = 'Oficina com estopa suja de solvente, sem manifesto.';
const pedir = (env, { senha = 'senha com acentuação', caso = CASO, method = 'POST' } = {}) => worker.fetch(new Request('https://b.test/api/vetorizada', {
  method, headers: senha ? { Authorization: `Bearer ${encodeURIComponent(senha)}` } : {}, body: method === 'POST' ? JSON.stringify({ caso }) : undefined,
}), env, { waitUntil() {} });

test('sem o segredo a rota fica fechada; sem a senha certa nada é gasto', async () => {
  const env = ambiente();
  assert.equal((await pedir({ ...env, VETORIZADA_SENHA: undefined })).status, 503);
  assert.equal((await pedir(env, { senha: '' })).status, 401);
  assert.equal((await pedir(env, { senha: 'outra' })).status, 401);
  assert.equal(env.pedidos.length, 0);
  assert.equal((await pedir({ ...env, TENTATIVAS_SENHA: { limit: async () => ({ success: false }) } })).status, 429);
  assert.deepEqual(await (await pedir(env, { method: 'GET' })).json(), { limite: LIMITE_DIARIO, usadas: 0 });
});

test('o limite do dia vale mesmo com pedidos juntos, e recomeça no dia seguinte', async () => {
  const env = ambiente();
  const r = await Promise.all(Array.from({ length: LIMITE_DIARIO + 3 }, () => reservarConsulta(env, '2026-12-29')));
  assert.equal(r.filter((x) => x !== null).length, LIMITE_DIARIO);
  assert.equal(await reservarConsulta(env, '2026-12-30'), 1);
  assert.equal(diaDeHoje(new Date('2026-12-30T02:59:00Z')), '2026-12-29'); // dia de Brasília
});

test('com o limite atingido, responde 429 sem chamar a IA', async () => {
  const env = ambiente();
  for (let i = 0; i < LIMITE_DIARIO; i++) await reservarConsulta(env);
  assert.equal((await pedir(env)).status, 429);
  assert.equal(env.pedidos.length, 0);
});

test('caso curto ou longo demais não conta no limite', async () => {
  const env = ambiente();
  assert.equal((await pedir(env, { caso: 'poço' })).status, 400);
  assert.equal((await pedir(env, { caso: 'a'.repeat(6001) })).status, 400);
  assert.equal((await (await pedir(env, { method: 'GET' })).json()).usadas, 0);
});

test('busca completa: sem revogada nem auxiliar, com o dispositivo da base e as tiradas à vista', async () => {
  const env = ambiente();
  const r = await pedir(env);
  assert.equal(r.headers.get('Cache-Control'), 'no-store');
  const d = await r.json();
  assert.equal(r.status, 200, JSON.stringify(d));
  assert.deepEqual(d.normas.map((n) => n.legislacao_slug).sort(), ['residuos', 'so-sumula']);
  assert.deepEqual(d.fora_da_triagem.map((n) => n.legislacao_slug), ['aeroporto']);
  const n = d.normas.find((x) => x.legislacao_slug === 'residuos');
  assert.equal(n.dispositivo.id_html, 'art1_cpt');
  assert.match(n.dispositivo.texto, /apresenta o manifesto/);
  assert.equal(d.coletas_com_falha, 0);
  assert.equal(d.usadas, 1);
  assert.ok(d.neurons > 0);
  // o caso não fica gravado no banco
  assert.deepEqual(env.db.prepare('SELECT * FROM vetorizada_uso').all().map((x) => Object.keys(x)), [['dia', 'consultas']]);
});

test('norma achada só pela súmula recebe trecho antes do julgamento', async () => {
  // 25 normas mais curtas ocupam as 20 vagas da expressão "manifesto": a 5 só entra pela súmula
  const db = banco();
  for (let id = 100; id < 125; id++) {
    db.prepare("INSERT INTO legislacoes VALUES (?, 'Norma aeroporto', ?, '', '', 'Lei', 'federal', 2020, 0, 'vigente')").run(id, `n${id}`);
    db.prepare("INSERT INTO dispositivos VALUES (?, ?, 'caput', 'Art. 1º', 'manifesto', '', 'art1_cpt', 0, 1)").run(id * 10, id);
    db.prepare("INSERT INTO dispositivos_fts (rowid, texto) VALUES (?, 'manifesto')").run(id * 10);
  }
  const env = ambiente({ db });
  await pedir(env);
  const julgamento = env.pedidos.at(-1)[1].content;
  assert.match(julgamento, /Norma so-sumula[^\n]*\n\s+Achada ao procurar: [^\n]*\n\s+a\) Art\. 1º[^\n]*manifesto do resíduo é obrigatório/);
});

test('letra que não existe não vira dispositivo; norma sem resposta sai como não avaliada', async () => {
  const d = await (await pedir(ambiente({ julgar: () => '1|A|1|c|Exige manifesto.' }))).json();
  assert.equal(d.normas[0].classe, 'A');
  assert.equal(d.normas[0].dispositivo, null);
  assert.equal(d.normas[1].classe, 'N');
  assert.equal(d.nao_avaliadas, 1);
});

test('artigo com efeitos suspensos vai marcado ao julgamento', async () => {
  const db = banco();
  db.exec("UPDATE dispositivos SET texto = texto || ' (Efeitos suspensos pela Portaria X)' WHERE id = 10");
  const env = ambiente({ db });
  await pedir(env);
  assert.match(env.pedidos.at(-1)[1].content, /a\) Art\. 1º \[EFEITOS SUSPENSOS\]: O gerador/);
});

test('triagem sem resposta não tira nenhuma norma', async () => {
  const d = await (await pedir(ambiente({ triar: () => '' }))).json();
  assert.deepEqual(d.fora_da_triagem, []);
  assert.equal(d.total, 3);
});

test('falha da IA vira erro claro, sem o texto do caso', async () => {
  const env = ambiente();
  env.AI.run = async () => { throw new Error('fora do ar'); };
  const r = await pedir(env);
  assert.equal(r.status, 502);
  assert.doesNotMatch(await r.text(), /estopa/);
});

test('leitura das respostas do modelo, pontos e ordem fixa', () => {
  assert.deepEqual(lerAspectos('Claro! Segue:\n- Poço | captação por poço | poço tubular ; "água subterrânea"\nPoço | repetido | x y')
    .map((a) => [a.aspecto, a.expressoes]), [['Poço', ['poço tubular', 'água subterrânea']]]);
  const j = lerJulgamento('1|A|1|b|Exige outorga.\n2|b||-|Confirmar se há poço.\n9|A|1|a|fora\ntexto solto', 2);
  assert.deepEqual([...j.keys()], [1, 2]);
  assert.deepEqual(j.get(1), { classe: 'A', peso: 1, trecho: 1, motivo: 'Exige outorga.' });
  assert.deepEqual([j.get(2).classe, j.get(2).peso, j.get(2).trecho], ['B', 3, -1]);
  const p = pontuar([{ aspecto: 'x', ids: [7, 8] }, { aspecto: 'y', ids: [8] }]);
  assert.deepEqual(p.map((n) => n.id), [8, 7]);
  assert.deepEqual(p[0].aspectos, ['x', 'y']);
  // só as duas primeiras de cada aspecto dispensam a triagem
  assert.deepEqual(pontuar([{ aspecto: 'x', ids: [1, 2, 3] }]).map((n) => n.direta), [true, true, false]);
  const n = (legislacao_slug, classe, peso, pontos) => ({ legislacao_slug, classe, peso, pontos });
  assert.deepEqual(ordenar([n('c', 'C', 1, 9), n('n', 'N', 3, 9), n('b', 'B', 1, 9), n('a2', 'A', 2, 9), n('a1', 'A', 1, 1)]).map((x) => x.legislacao_slug), ['a1', 'a2', 'b', 'n', 'c']);
  assert.deepEqual(intercalar([1, 2, 3, 4, 5], 3), [[1, 3, 5], [2, 4]]);
});
