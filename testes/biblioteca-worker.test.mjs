import test from 'node:test';
import assert from 'node:assert/strict';
import { DatabaseSync } from 'node:sqlite';
import worker, { construirConsultaSimples, faixaDaNorma, NOTA_MINIMA, textoIndexado, textoNorma, cosseno, agruparPorNorma, primeirosPorTipo, prepararConfig, ambitosCitados, tagsCitadas, pesosDaPergunta, notaUnificada, citacoesDaPergunta, termosParaEspecificar, sortearTermos, quantizar, desquantizar, sincronizarVetores, montarLotes, deveSincronizar, cargaCompleta } from '../cloudflare/biblioteca/worker.mjs';

test('lista de dispositivos oferece continuação sem truncar o localizador', async () => {
  const chamadas = [];
  const env = { DB: { prepare(sql) {
    return { bind(...args) {
      chamadas.push({ sql, args });
      const offset = args.at(-1);
      return { async all() {
        return { results: Array.from({ length: offset === 0 ? 1000 : 1 }, (_, i) => ({
          legislacao_slug: 'norma-teste', dispositivo_id_html: `art${offset + i + 1}`,
        })) };
      } };
    } };
  } } };
  const url = 'https://biblioteca.test/api/buscar?q=efluentes&slug=norma-teste&tipo=inciso';
  const primeira = await (await worker.fetch(new Request(url), env)).json();
  assert.equal(primeira.total, 1000);
  assert.equal(primeira.proximo_offset, 1000);
  const segunda = await (await worker.fetch(new Request(`${url}&offset=${primeira.proximo_offset}`), env)).json();
  assert.equal(segunda.total, 1);
  assert.equal(segunda.proximo_offset, null);
  assert.equal(segunda.resultados[0].dispositivo_id_html, 'art1001');
  assert.deepEqual(chamadas[1].args, ['efluentes OR efluent OR efluente', 'norma-teste', 'inciso', 1000]);
  assert.match(chamadas[1].sql, /d\.revogado = 0/);
  assert.match(chamadas[1].sql, /ORDER BY d\.ordem, d\.id LIMIT 1000 OFFSET \?/);
});

test('deslocamento inválido não chega ao D1', async () => {
  for (const offset of ['-1', '1.5', 'NaN']) {
    const r = await worker.fetch(new Request(`https://biblioteca.test/api/buscar?q=efluentes&slug=norma&offset=${offset}`), {});
    assert.equal(r.status, 400);
  }
});

function bancoFalso(chamadas, results = []) {
  return { DB: { prepare(sql) {
    const exec = (args) => ({ async all() { chamadas.push({ sql, args }); return { results }; } });
    return { bind: (...args) => exec(args), all: () => exec([]).all() };
  } } };
}

test('consulta simples exige todos os termos (com plural) e dá bônus à frase e à proximidade', async () => {
  const chamadas = [];
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?q=Resíduos%20sólidos&agrupar=norma'), bancoFalso(chamadas))).json();
  assert.equal(r.modo, 'simples');
  assert.equal(r.consulta_executada,
    '((residuos OR residuo) AND (solidos OR solido)) OR "residuos solidos" OR NEAR(residuos solidos, 5)');
  assert.deepEqual(r.termos, ['residuos', 'residuo', 'solidos', 'solido']);
  const fts = chamadas.find((c) => /PARTITION BY legislacao_id/.test(c.sql));
  assert.equal(fts.args[0], r.consulta_executada);
});

test('faixas da consulta simples: título, depois súmula (ou título + súmula), depois texto', () => {
  const g = (...ts) => ts.map((t) => [t]);
  const nome = 'Resolução CONAMA nº 430/2011';
  const ementa = 'Dispõe sobre as condições e padrões de lançamento de efluentes';
  assert.equal(faixaDaNorma(g('conama'), nome, ementa), 1);
  assert.equal(faixaDaNorma(g('conama', '430'), nome, ementa), 1);
  assert.equal(faixaDaNorma(g('efluentes'), nome, ementa), 2);
  assert.equal(faixaDaNorma(g('conama', 'efluentes'), nome, ementa), 2);
  assert.equal(faixaDaNorma(g('dragagem'), nome, ementa), 3);
  assert.equal(faixaDaNorma(g('conama', 'dragagem'), nome, ementa), 3);
  // palavra inteira: "con" não casa com "conama"; plural pelas variantes do grupo
  assert.equal(faixaDaNorma(g('con'), nome, ementa), 3);
  assert.equal(faixaDaNorma([['efluente', 'efluentes']], nome, ementa), 2);
});

test('consulta simples agrupada ordena por faixa e acrescenta norma do título sem dispositivo', async () => {
  const chamadas = [];
  const env = { DB: { prepare(sql) {
    return { bind(...args) { return { async all() {
      chamadas.push({ sql, args });
      if (/SELECT l\.id, l\.nome, l\.apelido/.test(sql)) return { results: [
        { id: 1, nome: 'Resolução CONAMA nº 430/2011', ementa: 'Padrões de lançamento de efluentes' },
        { id: 2, nome: 'Lei Federal nº 9.433/1997', ementa: 'Política Nacional de Recursos Hídricos' },
        { id: 3, nome: 'Resolução CONAMA nº 1/1986', ementa: 'Avaliação de impacto ambiental' },
      ] };
      if (/PARTITION BY legislacao_id/.test(sql)) return { results: [
        { legislacao_id: 1, legislacao_slug: 'conama-430', ocorrencias: 2 },
        { legislacao_id: 2, legislacao_slug: 'lei-9433', ocorrencias: 1 },
      ] };
      return { results: [{ id: 3, legislacao_nome: 'Resolução CONAMA nº 1/1986', legislacao_slug: 'conama-1-1986' }] };
    } }; } };
  } } };
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?q=conama&agrupar=norma'), env, { waitUntil() {} })).json();
  const fts = chamadas.find((c) => /PARTITION BY legislacao_id/.test(c.sql));
  assert.match(fts.sql, /ORDER BY CASE WHEN o\.legislacao_id IN/);
  assert.deepEqual(fts.args.slice(-3), ['[1,3]', '[]', 100]);
  assert.deepEqual(r.normas.map((n) => [n.legislacao_slug, n.faixa, n.ocorrencias]),
    [['conama-430', 1, 2], ['conama-1-1986', 1, 0], ['lei-9433', 3, 1]]);
});

test('consulta avançada agrupada não usa faixas', async () => {
  const chamadas = [];
  await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=avancado&q=conama&agrupar=norma'), bancoFalso(chamadas), { waitUntil() {} });
  assert.ok(!chamadas.some((c) => /l\.apelido/.test(c.sql)));
});

test('consulta simples ignora palavras vazias, mas mantém a frase como foi digitada', () => {
  assert.equal(construirConsultaSimples('Licenciamento de dragagem'),
    '((licenciamento OR licenciamentos) AND (dragagem OR dragagens)) OR "licenciamento de dragagem" OR NEAR(licenciamento dragagem, 5)');
  assert.equal(construirConsultaSimples('área de proteção de manancial'),
    '((area OR areas) AND (protecao OR protecoes OR protecaos OR protecaes) AND (manancial OR mananciais)) '
    + 'OR "area de protecao de manancial" OR NEAR(area protecao manancial, 5)');
});

test('consulta simples com um termo só não ganha AND nem frase', () => {
  assert.equal(construirConsultaSimples('dragagem'), 'dragagem OR dragagens');
  assert.equal(construirConsultaSimples('de dragagem'), 'dragagem OR dragagens');
});

test('consulta simples só com palavras vazias busca literalmente', () => {
  assert.equal(construirConsultaSimples('sobre'), 'sobre OR sobres');
  assert.equal(construirConsultaSimples('para com'),
    '((para OR paras) AND (com OR cons)) OR "para com" OR NEAR(para com, 5)');
});

test('hectare (ha) não é palavra vazia', () => {
  assert.match(construirConsultaSimples('supressão 50 ha'), /AND \(ha OR has\)/);
});

test('consulta avançada vai ao FTS5 como foi escrita, com os filtros de norma', async () => {
  const chamadas = [];
  const q = 'NEAR(lançamento efluente, 10) AND "corpo receptor"';
  const url = `https://biblioteca.test/api/buscar?modo=avancado&agrupar=norma&q=${encodeURIComponent(q)}&tipo_norma=resolucao,portaria&esfera=estadual&ano=2020&ocultar_revogados=false`;
  const r = await (await worker.fetch(new Request(url), bancoFalso(chamadas))).json();
  assert.equal(r.modo, 'avancado');
  assert.deepEqual(r.termos, ['corpo receptor', 'lançamento', 'efluente']);
  assert.deepEqual(chamadas[0].args, [q, 'resolucao', 'portaria', 'estadual', 2020, '[]', '[]', 100]); // sem faixas na avançada
  assert.match(chamadas[0].sql, /l\.tipo_norma IN \(\?,\?\)/);
  assert.doesNotMatch(chamadas[0].sql, /revogado = 0/);
});

test('revogados ficam de fora por padrão (norma e dispositivo)', async () => {
  const chamadas = [];
  await worker.fetch(new Request('https://biblioteca.test/api/buscar?q=outorga'), bancoFalso(chamadas));
  assert.match(chamadas[0].sql, /COALESCE\(l\.situacao, 'vigente'\) <> 'revogada' AND d\.revogado = 0/);
  // a coluna l.revogado veio da tag de controle #revogado (dispositivos), não da situação da norma
  assert.doesNotMatch(chamadas[0].sql, /l\.revogado, 0\) = 0/);
});

test('consulta vazia não chega ao D1', async () => {
  for (const q of ['', 'a', 'and or']) {
    const r = await worker.fetch(new Request(`https://biblioteca.test/api/buscar?q=${encodeURIComponent(q)}`), {});
    assert.equal(r.status, 400);
  }
});

test('expressão FTS5 inválida responde 400 com a dica', async () => {
  const env = { DB: { prepare() { return { bind() { return { async all() { throw new Error('fts5: syntax error near "NOT"'); } }; } }; } } };
  const r = await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=avancado&q=NOT%20x'), env);
  assert.equal(r.status, 400);
  assert.match((await r.json()).dica, /MAIÚSCULAS/);
});

test('/api/filtros lista tipos, esferas e anos', async () => {
  const chamadas = [];
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/filtros'), bancoFalso(chamadas, [{ valor: 'lei', total: 3 }]))).json();
  assert.deepEqual(Object.keys(r), ['tipos', 'esferas', 'anos']);
  assert.equal(chamadas.length, 3);
});
// ── Lacunas: buscas sem resultado ──────────────────────────────────────────────────────
function bancoComLacunas({ resultados = [], aoGravar } = {}) {
  const chamadas = [];
  return {
    chamadas,
    DB: { prepare(sql) {
      const exec = (args) => ({
        async all() { chamadas.push({ sql, args }); return { results: resultados }; },
        async run() { chamadas.push({ sql, args }); if (aoGravar) return aoGravar(sql, args); return { success: true }; },
      });
      return { bind: (...args) => exec(args), all: () => exec([]).all(), run: () => exec([]).run() };
    } },
  };
}

function contextoComEspera() {
  const tarefas = [];
  return { tarefas, ctx: { waitUntil: (p) => tarefas.push(p) } };
}

const gravacoes = (chamadas) => chamadas.filter((c) => /INSERT INTO buscas_sem_resultado/.test(c.sql));

test('busca agrupada sem nenhuma norma registra a lacuna via waitUntil', async () => {
  const banco = bancoComLacunas();
  const { tarefas, ctx } = contextoComEspera();
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?q=licenciamento%20de%20dragagem&agrupar=norma'), banco, ctx)).json();
  assert.equal(r.total_normas, 0);
  assert.equal(tarefas.length, 1);
  await Promise.all(tarefas);
  const [insert] = gravacoes(banco.chamadas);
  assert.ok(insert, 'esperava um INSERT em buscas_sem_resultado');
  assert.match(insert.sql, /ON CONFLICT \(termo_normalizado, modo\) DO UPDATE/);
  assert.match(insert.sql, /ocorrencias\s+= ocorrencias \+ 1/);
  assert.deepEqual(insert.args, ['licenciamento de dragagem', 'licenciamento de dragagem', 'simples', '{"ocultar_revogados":true}']);
});

test('busca com resultado não registra lacuna', async () => {
  const banco = bancoComLacunas({ resultados: [{ legislacao_slug: 'norma', dispositivo_id_html: 'art1', ocorrencias: 2 }] });
  const { tarefas, ctx } = contextoComEspera();
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?q=efluentes&agrupar=norma'), banco, ctx)).json();
  assert.equal(r.total_normas, 1);
  assert.equal(tarefas.length, 0);
  assert.equal(gravacoes(banco.chamadas).length, 0);
});

test('chamada com slug não registra lacuna', async () => {
  const banco = bancoComLacunas();
  const { tarefas, ctx } = contextoComEspera();
  await worker.fetch(new Request('https://biblioteca.test/api/buscar?q=efluentes&slug=norma'), banco, ctx);
  assert.equal(tarefas.length, 0);
  assert.equal(gravacoes(banco.chamadas).length, 0);
});

test('consulta inválida não registra lacuna', async () => {
  const banco = bancoComLacunas();
  const { tarefas, ctx } = contextoComEspera();
  const r = await worker.fetch(new Request('https://biblioteca.test/api/buscar?q=and%20or&agrupar=norma'), banco, ctx);
  assert.equal(r.status, 400);
  assert.equal(tarefas.length, 0);
});

test('termo com menos de 3 caracteres não registra lacuna', async () => {
  const banco = bancoComLacunas();
  const { tarefas, ctx } = contextoComEspera();
  const r = await worker.fetch(new Request('https://biblioteca.test/api/buscar?q=ar&agrupar=norma'), banco, ctx);
  assert.equal(r.status, 200);
  assert.equal(tarefas.length, 0);
  assert.equal(gravacoes(banco.chamadas).length, 0);
});

test('falha ao gravar a lacuna não altera a resposta da busca', async () => {
  const banco = bancoComLacunas({ aoGravar() { throw new Error('D1 indisponível'); } });
  const { tarefas, ctx } = contextoComEspera();
  const r = await worker.fetch(new Request('https://biblioteca.test/api/buscar?q=licenciamento%20de%20dragagem&agrupar=norma'), banco, ctx);
  assert.equal(r.status, 200);
  assert.equal((await r.json()).total_normas, 0);
  await Promise.all(tarefas); // o erro é engolido: a promessa não pode rejeitar
});

test('/api/lacunas exige o token e responde 404 sem ele', async () => {
  const banco = bancoComLacunas();
  const env = { DB: banco.DB, LACUNAS_TOKEN: 'token-longo-de-teste' };
  assert.equal((await worker.fetch(new Request('https://biblioteca.test/api/lacunas'), env)).status, 404);
  assert.equal((await worker.fetch(new Request('https://biblioteca.test/api/lacunas?token=errado'), env)).status, 404);
  assert.equal((await worker.fetch(new Request('https://biblioteca.test/api/lacunas?token=token-longo-de-teste'), env)).status, 200);
  // sem o secret configurado, também 404
  assert.equal((await worker.fetch(new Request('https://biblioteca.test/api/lacunas?token=token-longo-de-teste'), { DB: banco.DB })).status, 404);
});

test('/api/lacunas.csv exporta as lacunas filtradas', async () => {
  const banco = bancoComLacunas({ resultados: [{ id: 1, termo_original: 'dragagem', termo_normalizado: 'dragagem', modo: 'simples', filtros: '{}', ocorrencias: 3, primeira_vez: '2026-11-28 10:00:00', ultima_vez: '2026-11-28 12:00:00', status: 'pendente', observacao: null }] });
  const env = { DB: banco.DB, LACUNAS_TOKEN: 'token-longo-de-teste' };
  const r = await worker.fetch(new Request('https://biblioteca.test/api/lacunas.csv?token=token-longo-de-teste&status=pendente'), env);
  assert.equal(r.status, 200);
  assert.match(r.headers.get('content-type'), /text\/csv/);
  const csv = await r.text();
  assert.match(csv, /"termo","modo","filtros"/);
  assert.match(csv, /"dragagem","simples"/);
});

test('POST /api/lacunas grava status e observação', async () => {
  const banco = bancoComLacunas();
  const env = { DB: banco.DB, LACUNAS_TOKEN: 'token-longo-de-teste' };
  const corpo = new URLSearchParams({ id: '7', status: 'resolvido', observacao: 'entrou na carga de dezembro', voltar_status: 'pendente', voltar_ordem: 'ocorrencias' });
  const r = await worker.fetch(new Request('https://biblioteca.test/api/lacunas?token=token-longo-de-teste', { method: 'POST', body: corpo }), env);
  assert.equal(r.status, 303);
  const update = banco.chamadas.find((c) => /UPDATE buscas_sem_resultado/.test(c.sql));
  assert.deepEqual(update.args, ['resolvido', 'entrou na carga de dezembro', 7]);
});

// ── Busca por sentido ───────────────────────────────────────────────────────────────────
// matches: índice de dispositivos; normasHits: índice de normas; linhas: dispositivos do D1;
// normas: legislacoes do D1; guardados: vetores do índice de normas (getByIds);
// config: /sentido/config.json servido pelos ASSETS (sem ela, todas as normas são "ambos")
function ambienteSentido({ matches = [], normasHits = [], linhas = [], normas = [], guardados = [], chamadas = {}, config = null, palavra = [], sumulas = [] } = {}) {
  chamadas.sql = []; chamadas.query = []; chamadas.queryNormas = []; chamadas.ai = []; chamadas.getByIds = [];
  return {
    ASSETS: { async fetch(req) { return config && new URL(req.url).pathname === '/sentido/config.json' ? Response.json(config) : new Response('', { status: 404 }); } },
    AI: { async run(modelo, entrada) { chamadas.ai.push({ modelo, entrada }); return { shape: [entrada.text.length, 3], data: entrada.text.map(() => [1, 0, 0]) }; } },
    VECTORIZE: { async query(vetor, opcoes) { chamadas.query.push(opcoes); return { count: matches.length, matches }; } },
    VECTORIZE_NORMAS: {
      async query(vetor, opcoes) { chamadas.queryNormas.push(opcoes); return { count: normasHits.length, matches: normasHits }; },
      async getByIds(ids) { chamadas.getByIds.push(ids); return guardados.filter((g) => ids.includes(g.id)); },
    },
    DB: { prepare(sql) {
      const exec = (args) => ({
        async all() { chamadas.sql.push({ sql, args }); return { results: SQL_NORMAS.test(sql) ? normas : /dispositivos_fts MATCH/.test(sql) ? palavra : /SELECT l\.id, l\.ementa FROM legislacoes/.test(sql) ? sumulas : linhas }; },
        async run() { chamadas.sql.push({ sql, args }); return {}; },
      });
      return { bind: (...args) => exec(args), all: () => exec([]).all(), run: () => exec([]).run() };
    } },
  };
}
const SQL_NORMAS = /FROM legislacoes l\s+WHERE \(l\.id IN/;

test('busca por sentido agrupa por norma e ordena pela nota da norma', async () => {
  const chamadas = {};
  const env = ambienteSentido({
    chamadas,
    // dispositivos: o 20 (norma 2, mineração) tem nota um pouco maior que o 10 (norma 1, indústria)
    matches: [{ id: '20', score: NOTA_MINIMA + 0.04 }, { id: '10', score: NOTA_MINIMA + 0.03 }, { id: '11', score: NOTA_MINIMA + 0.01 }, { id: '30', score: NOTA_MINIMA - 0.01 }],
    // normas: a súmula da norma 1 é a mais próxima; a 3 e a 4 não têm peso, âmbito, palavra nem dispositivo
    normasHits: [{ id: '1', score: 0.84 }, { id: '3', score: 0.7 }, { id: '4', score: 0.55 }, { id: '2', score: 0.62 }],
    linhas: [
      { dispositivo_id: 10, legislacao_id: 1, legislacao_slug: 'in-industria', dispositivo_id_html: 'art4_cpt_inc8' },
      { dispositivo_id: 11, legislacao_id: 1, legislacao_slug: 'in-industria', dispositivo_id_html: 'art4' },
      { dispositivo_id: 20, legislacao_id: 2, legislacao_slug: 'in-mineracao', dispositivo_id_html: 'art4_cpt_inc7' },
    ],
    normas: [
      { id: 2, legislacao_slug: 'in-mineracao', legislacao_ementa: 'licenciamento de empreendimentos minerários' },
      { id: 1, legislacao_slug: 'in-industria', legislacao_ementa: 'licenciamento de empreendimentos industriais' },
      { id: 3, legislacao_slug: 'res-geral', legislacao_ementa: 'licenciamento ambiental' },
    ],
  });
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=licenciamento%20de%20atividades%20industriais'), env)).json();
  assert.equal(r.modo, 'sentido');
  assert.equal(r.nota_minima, NOTA_MINIMA);
  assert.equal(r.nota_minima_norma, undefined); // o corte de 0,65 da norma saiu (Leo, 31/12/2026)
  assert.deepEqual(r.normas.map((n) => [n.legislacao_slug, n.nota]), [['in-industria', 0.84], ['in-mineracao', 0.62]]);
  const [industria, mineracao] = r.normas; // a res-geral só tem a nota de sentido: não entra
  assert.equal(industria.link, 'in-industria.html');
  assert.equal(industria.total_dispositivos, 2);
  assert.deepEqual(industria.dispositivos.map((d) => d.link), ['in-industria.html#art4_cpt_inc8', 'in-industria.html#art4']);
  assert.equal(mineracao.dispositivos.length, 1); // entrou só pelo dispositivo
  assert.equal(chamadas.ai.length, 1); // um vetor só para os dois índices
  assert.equal(chamadas.ai[0].modelo, '@cf/baai/bge-m3');
  assert.deepEqual(chamadas.query[0], { topK: 50, returnValues: true, returnMetadata: 'none', filter: { revogado: 0 } });
  assert.deepEqual(chamadas.queryNormas[0], { topK: 50, returnValues: true, returnMetadata: 'none' });
  assert.deepEqual(JSON.parse(chamadas.sql[0].args[0]), [20, 10, 11]); // o 30 ficou abaixo da nota e nem vai ao D1
  assert.match(chamadas.sql[0].sql, /d\.revogado = 0/); // mesmos filtros das outras consultas
  const sqlNormas = chamadas.sql.find((c) => SQL_NORMAS.test(c.sql));
  assert.deepEqual(JSON.parse(sqlNormas.args[0]).sort(), [1, 2, 3, 4]); // todas as do índice são candidatas
  assert.match(sqlNormas.sql, /situacao, 'vigente'\) <> 'revogada'/);
  assert.equal(chamadas.getByIds.length, 0); // todas as notas vieram do índice
});

test('norma que veio só por dispositivo, fora do topK das normas, recebe a nota exata pelo vetor guardado', async () => {
  const chamadas = {};
  const env = ambienteSentido({
    chamadas,
    matches: [{ id: '7', score: NOTA_MINIMA + 0.02 }],
    linhas: [{ dispositivo_id: 7, legislacao_id: 9, legislacao_slug: 'norma-x', dispositivo_id_html: 'art1' }],
    normas: [{ id: 9, legislacao_slug: 'norma-x' }],
    guardados: [{ id: '9', values: [1, 1, 0] }],
  });
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=assunto'), env)).json();
  assert.deepEqual(chamadas.getByIds, [['9']]);
  assert.equal(r.normas[0].nota, Math.round(1000 / Math.sqrt(2)) / 1000); // cosseno de [1,0,0] e [1,1,0]
});

test('norma ainda sem vetor entra pelo dispositivo, sem nota, depois das que têm nota', () => {
  const normas = [{ id: 1, legislacao_slug: 'a' }, { id: 2, legislacao_slug: 'b' }];
  const notas = new Map([[2, 0.7]]);
  const disps = [{ legislacao_id: 1, nota: 0.9, link: 'a.html#art1' }, { legislacao_id: 2, nota: 0.7, link: 'b.html#art1' }];
  assert.deepEqual(agruparPorNorma(normas, notas, disps).normas.map((n) => [n.legislacao_slug, n.nota]), [['b', 0.7], ['a', null]]);
});

test('busca por sentido sem nota suficiente volta vazia', async () => {
  const chamadas = {};
  const env = ambienteSentido({ chamadas, matches: [{ id: '1', score: NOTA_MINIMA - 0.05 }], normasHits: [{ id: '1', score: 0.6 }] });
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=assunto%20sem%20norma&ocultar_revogados=false'), env)).json();
  assert.equal(r.total, 0);
  assert.deepEqual(r.normas, []);
  assert.ok(chamadas.sql.some((c) => /dispositivos_fts MATCH/.test(c.sql)));
  assert.equal(chamadas.query[0].filter, undefined); // revogados à mostra: sem filtro no Vectorize
});

test('busca por sentido vazia não gera vetor', async () => {
  const chamadas = {};
  const r = await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=%20'), ambienteSentido({ chamadas }));
  assert.equal(r.status, 400);
  assert.equal(chamadas.ai.length, 0);
});

test('texto da norma junta nome e súmula', () => {
  assert.equal(textoNorma({ nome: 'IN IAT 65/2025', ementa: 'Estabelece critérios para o licenciamento de Empreendimentos Industriais.' }),
    'IN IAT 65/2025\nEstabelece critérios para o licenciamento de Empreendimentos Industriais.');
  assert.equal(textoNorma({ nome: 'Lei X', ementa: null }), 'Lei X');
});

test('cosseno', () => {
  assert.equal(cosseno([1, 0], [1, 0]), 1);
  assert.equal(cosseno([1, 0], [0, 1]), 0);
  assert.equal(cosseno([0, 0], [1, 0]), 0);
});

test('texto indexado junta norma, estrutura, rótulo completo e texto', () => {
  assert.equal(textoIndexado({ nome: 'IN IAT 28/2026', estrutura: 'CAPÍTULO II – DA LI', rotulo: 'alínea "j"', id_html: 'art19_cpt_inc6_alij', texto: 'plano de controle' }),
    'IN IAT 28/2026\nCAPÍTULO II – DA LI\nArt. 19, caput, inciso VI, alínea "j"\nplano de controle');
  assert.equal(textoIndexado({ nome: 'X', texto: 'a'.repeat(9000) }).length, 8000);
});

test('sincronização indexa só os pendentes e apaga os órfãos, nos dois índices', async () => {
  const lotes = [], lotesNormas = [];
  const apagados = [], apagadasNormas = [];
  const escritas = [];
  const textos = [];
  const pendentes = [
    { id: 1, slug: 'n', nome: 'Norma', situacao: 'vigente', estrutura: null, rotulo: 'Art. 1º', id_html: 'art1', texto: 'a', revogado: 0, assinatura: 's1' },
    { id: 2, slug: 'n', nome: 'Norma', situacao: 'revogada', estrutura: null, rotulo: 'Art. 2º', id_html: 'art2', texto: 'b', revogado: 0, assinatura: 's2' },
  ];
  const assinatura = (...partes) => partes.join('\x1f');
  const normasPendentes = [
    { id: 5, slug: 'n', nome: 'Norma', ementa: 'Dispõe sobre o licenciamento.', situacao: 'revogada', atual: null },
    // já indexada com a assinatura atual: fica como está
    { id: 6, slug: 'm', nome: 'Outra', ementa: 'Sem mudança.', situacao: 'vigente', atual: assinatura('m', 'Outra', 'Sem mudança.', 'vigente', '') },
    // indexada antes do âmbito: a assinatura muda e o vetor é refeito com o âmbito
    { id: 7, slug: 'in-ind', nome: 'IN 65', ementa: 'Licenciamento industrial.', situacao: 'vigente', atual: assinatura('in-ind', 'IN 65', 'Licenciamento industrial.', 'vigente', '') },
  ];
  const config = { normas: { 'in-ind': { uso: 'norma', ambito: ['industria', 'industrial'] } }, sinonimos: {} };
  const env = {
    AI: { async run(_m, { text }) { textos.push(...text); return { data: text.map(() => [1, 0, 0]) }; } },
    VECTORIZE: { async upsert(v) { lotes.push(v); }, async deleteByIds(ids) { apagados.push(...ids); } },
    VECTORIZE_NORMAS: { async upsert(v) { lotesNormas.push(v); }, async deleteByIds(ids) { apagadasNormas.push(...ids); } },
    ASSETS: { async fetch() { return Response.json(config); } },
    DB: {
      prepare(sql) {
        const resultado = () => {
          if (/LEFT JOIN dispositivos d ON d\.id = v\.dispositivo_id/.test(sql)) return [{ id: 99 }];
          if (/LEFT JOIN legislacoes l ON l\.id = v\.legislacao_id/.test(sql)) return [{ id: 77 }];
          if (/LEFT JOIN vetores_normas v/.test(sql)) return normasPendentes;
          return pendentes;
        };
        const exec = (args) => ({
          async all() { return { results: resultado() }; },
          async run() { return {}; },
          sql, args,
        });
        return { bind: (...args) => exec(args), all: () => exec([]).all(), run: () => exec([]).run() };
      },
      async batch(stmts) { escritas.push(...stmts); },
    },
  };
  const r = await sincronizarVetores(env);
  assert.deepEqual(r, { removidos: 1, indexados: 2, normas_removidas: 1, normas_indexadas: 2 });
  assert.deepEqual(apagados, ['99']);
  assert.deepEqual(apagadasNormas, ['77']);
  assert.deepEqual(lotes[0].map((v) => [v.id, v.metadata]), [['1', { norma: 'n', revogado: 0 }], ['2', { norma: 'n', revogado: 1 }]]);
  assert.deepEqual(lotesNormas.flat().map((v) => [v.id, v.metadata]).sort(), [['5', { norma: 'n', revogado: 1 }], ['7', { norma: 'in-ind', revogado: 0 }]]);
  assert.ok(textos.includes('Norma\nDispõe sobre o licenciamento.')); // vetor da norma: nome + súmula
  assert.ok(textos.includes('IN 65\nLicenciamento industrial.\nÂmbito: industria; industrial')); // + âmbito
  assert.deepEqual(escritas.slice(0, 2).map((s) => s.args), [[1, 's1'], [2, 's2']]);
  assert.deepEqual(escritas.slice(2).map((s) => s.args).sort(), [
    [5, assinatura('n', 'Norma', 'Dispõe sobre o licenciamento.', 'revogada', '')],
    [7, assinatura('in-ind', 'IN 65', 'Licenciamento industrial.', 'vigente', 'industria|industrial')],
  ]);
  assert.match(escritas[2].sql, /INSERT INTO vetores_normas/);
});

test('sincronizarVetores apaga órfãos em lotes de até 100 ids (limite do Vectorize)', async () => {
  const chamadas = [], chamadasNormas = [];
  const limite = (lista) => async (ids) => { if (ids.length > 100) throw new Error('VECTOR_DELETE_ERROR (code = 40007)'); lista.push(ids); };
  const env = {
    AI: { async run(_m, { text }) { return { data: text.map(() => [1, 0, 0]) }; } },
    VECTORIZE: { async upsert() {}, deleteByIds: limite(chamadas) },
    VECTORIZE_NORMAS: { async upsert() {}, deleteByIds: limite(chamadasNormas) },
    ASSETS: { async fetch() { return Response.json({ normas: {}, sinonimos: {} }); } },
    DB: {
      prepare(sql) {
        const resultado = () => {
          if (/LEFT JOIN dispositivos d ON d\.id = v\.dispositivo_id/.test(sql)) return Array.from({ length: 1000 }, (_, i) => ({ id: i + 1 }));
          if (/LEFT JOIN legislacoes l ON l\.id = v\.legislacao_id/.test(sql)) return Array.from({ length: 150 }, (_, i) => ({ id: i + 1 }));
          return [];
        };
        const exec = () => ({ async all() { return { results: resultado() }; }, async run() { return {}; } });
        return { bind: () => exec(), all: () => exec().all(), run: () => exec().run() };
      },
      async batch() {},
    },
  };
  const r = await sincronizarVetores(env);
  assert.equal(r.removidos, 1000);
  assert.deepEqual(chamadas.map((c) => c.length), Array(10).fill(100));
  assert.equal(chamadas.flat().length, new Set(chamadas.flat()).size);
  assert.deepEqual(chamadasNormas.map((c) => c.length), [100, 50]);
});

test('âmbito citado: todas as palavras da expressão, pelo radical, com os sinônimos', () => {
  const cfg = prepararConfig({
    normas: {
      'in-ind': { uso: 'norma', ambito: ['industria', 'industrial'] },
      'in-agro': { uso: 'norma', ambito: ['agrotoxico'] },
      'in-patio': { uso: 'ambos', ambito: ['estacionamento caminhao'] },
      'pnrs': { uso: 'dispositivo', ambito: ['residuo'] }, // norma geral: âmbito não conta
    },
    sinonimos: { defensivo: ['agrotoxico'] },
  });
  const citados = (q) => Object.fromEntries(ambitosCitados(q, cfg));
  assert.deepEqual(citados('licenciamento de atividades industriais'), { 'in-ind': ['industrial'] });
  assert.deepEqual(citados('defensivos agrícolas'), { 'in-agro': ['agrotoxico'] });
  assert.deepEqual(citados('estacionamento de caminhões'), { 'in-patio': ['estacionamento caminhao'] });
  assert.deepEqual(citados('caminhões'), {}); // falta "estacionamento"
  assert.deepEqual(citados('resíduos sólidos'), {});
  assert.equal(cfg.usoDe('pnrs'), 'dispositivo');
  assert.equal(cfg.usoDe('fora-da-planilha'), 'ambos');
});

test('busca por sentido: norma geral vai para os dispositivos gerais e âmbito citado vem primeiro', async () => {
  const chamadas = {};
  const env = ambienteSentido({
    chamadas,
    config: {
      normas: {
        'in-industria': { uso: 'norma', ambito: ['industria', 'industrial'] },
        'in-mineracao': { uso: 'norma', ambito: ['mineracao'] },
        'pnrs': { uso: 'dispositivo', ambito: [] },
      },
      sinonimos: {},
    },
    matches: [{ id: '20', score: 0.69 }, { id: '40', score: 0.68 }, { id: '41', score: 0.66 }],
    normasHits: [{ id: '2', score: 0.61 }],
    linhas: [
      { dispositivo_id: 20, legislacao_id: 2, legislacao_slug: 'in-mineracao', dispositivo_id_html: 'art4_cpt_inc7' },
      { dispositivo_id: 40, legislacao_id: 4, legislacao_slug: 'pnrs', dispositivo_id_html: 'art20' },
      { dispositivo_id: 41, legislacao_id: 4, legislacao_slug: 'pnrs', dispositivo_id_html: 'art21' },
    ],
    normas: [
      { id: 2, legislacao_slug: 'in-mineracao' },
      { id: 4, legislacao_slug: 'pnrs' },
      { id: 1, legislacao_slug: 'in-industria' }, // veio só pelo âmbito citado
    ],
    guardados: [{ id: '1', values: [1, 1, 0] }, { id: '4', values: [0, 1, 0] }],
  });
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=licenciamento%20de%20atividades%20industriais'), env)).json();
  assert.deepEqual(r.normas.map((n) => [n.legislacao_slug, n.ambito_citado]), [['in-industria', ['industrial']], ['in-mineracao', []]]);
  assert.equal(r.normas[0].nota, Math.round(1000 / Math.sqrt(2)) / 1000); // nota exata pelo vetor guardado
  assert.deepEqual(r.normas[0].dispositivos, []);
  assert.deepEqual(r.dispositivos_gerais.map((d) => d.link), ['pnrs.html#art20', 'pnrs.html#art21']);
  assert.equal(r.total, 4);
  const sqlNormas = chamadas.sql.find((c) => SQL_NORMAS.test(c.sql));
  assert.deepEqual(JSON.parse(sqlNormas.args[1]), ['in-industria']); // pedida pelo slug
});

test('lacuna=0 não grava a busca vazia (avaliação pelo gabarito)', async () => {
  const a = ambienteLacunaSentido(119916, 119916);
  await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=licen%C3%A7a%20para%20areia&lacuna=0'), a.env, a.ctx);
  await a.esperar();
  assert.equal(a.gravadas.length, 0);
});

test('/api/sentido-diagnostico exige o token', async () => {
  const r = await worker.fetch(new Request('https://biblioteca.test/api/sentido-diagnostico?q=x'), { LACUNAS_TOKEN: 'segredo' });
  assert.equal(r.status, 404);
});

test('/api/sentido-diagnostico aceita o token no cabeçalho Authorization e recusa o errado', async () => {
  const env = { LACUNAS_TOKEN: 'segredo' };
  const pedir = (cab) => worker.fetch(new Request('https://biblioteca.test/api/sentido-diagnostico?q=', { headers: cab }), env);
  assert.equal((await pedir({ Authorization: 'Bearer errado' })).status, 404);
  assert.equal((await pedir({ Authorization: 'segredo' })).status, 404); // sem "Bearer"
  assert.notEqual((await pedir({ Authorization: 'Bearer segredo' })).status, 404);
  assert.notEqual((await pedir({ Authorization: 'bearer  segredo ' })).status, 404);
});

test('/api/lacunas continua exigindo o token na URL (o cabeçalho vale só no diagnóstico)', async () => {
  const r = await worker.fetch(new Request('https://biblioteca.test/api/lacunas', { headers: { Authorization: 'Bearer segredo' } }), { LACUNAS_TOKEN: 'segredo' });
  assert.equal(r.status, 404);
});

test('/api/sentido-diagnostico: n normas sem corte e nota exata das esperadas, mesmo fora do topK', async () => {
  const chamadas = {};
  const env = ambienteSentido({
    chamadas,
    config: { normas: { 'in-industria': { uso: 'norma', ambito: ['industrial'] }, 'in-mineracao': { uso: 'norma', ambito: [] } }, sinonimos: {} },
    normasHits: [{ id: '2', score: 0.61 }],
    normas: [{ id: 2, legislacao_slug: 'in-mineracao' }, { id: 1, legislacao_slug: 'in-industria', legislacao_situacao: 'revogada' }],
    guardados: [{ id: '1', values: [1, 1, 0] }],
  });
  const prepare = env.DB.prepare;
  env.DB.prepare = (sql) => ({ ...prepare(sql), async first() { return { indexados: 1, dispositivos: 1, normas_indexadas: 2, normas: 2 }; } });
  env.LACUNAS_TOKEN = 'segredo';
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/sentido-diagnostico?token=segredo&q=atividades%20industriais&n=50&esperadas=in-mineracao,in-industria,nao-existe'), env)).json();
  assert.equal(chamadas.queryNormas[0].topK, 50);
  assert.deepEqual(r.esperadas, [
    { norma: 'in-mineracao', encontrada: true, nota: 0.61, posicao: 1, uso: 'norma', situacao: 'vigente', ambito_citado: false },
    { norma: 'in-industria', encontrada: true, nota: Math.round(1000 / Math.sqrt(2)) / 1000, posicao: null, uso: 'norma', situacao: 'revogada', ambito_citado: true },
    { norma: 'nao-existe', encontrada: false },
  ]);
  assert.deepEqual(chamadas.getByIds, [['1']]); // só a que ficou fora do topK
  assert.deepEqual(r.normas.map((n) => [n.norma, n.situacao]), [['in-mineracao', 'vigente']]);
  const r2 = await (await worker.fetch(new Request('https://biblioteca.test/api/sentido-diagnostico?token=segredo&q=x&n=999'), env)).json();
  assert.equal(chamadas.queryNormas[1].topK, 50); // limitado ao topK do índice
  assert.deepEqual(r2.esperadas, []);
});

test('lotes de vetores contam cada texto pelo maior do lote', () => {
  const custo = (l) => l.length * Math.max(...l.map((t) => t.length));
  // o caso que estourou: 1 texto longo e 49 curtos
  const mistura = ['a'.repeat(8000), ...Array.from({ length: 49 }, () => 'b'.repeat(50))];
  const lotes = montarLotes(mistura);
  assert.ok(lotes.every((l) => custo(l) <= 100000));
  assert.equal(lotes.flat().length, 50);
  assert.deepEqual(lotes.map((l) => l.length), [49, 1]); // curtos juntos, o longo sozinho
  const longos = Array.from({ length: 50 }, () => 'a'.repeat(8000));
  assert.ok(montarLotes(longos).every((l) => l.length <= 12));
  assert.deepEqual(montarLotes(Array.from({ length: 120 }, () => 'b')).map((l) => l.length), [50, 50, 20]);
});

function ambienteLacunaSentido(indexados, total) {
  const gravadas = [];
  const promessas = [];
  const env = {
    AI: { async run(_m, { text }) { return { data: text.map(() => [0, 0, 1]) }; } },
    VECTORIZE: { async query() { return { matches: [] }; } },
    VECTORIZE_NORMAS: { async query() { return { matches: [] }; } },
    DB: { prepare(sql) {
      const exec = (args) => ({
        async run() { if (/INSERT INTO buscas_sem_resultado/.test(sql)) gravadas.push(args); return {}; },
        async first() { return { completa: indexados >= total ? 1 : 0 }; },
        async all() { return { results: [] }; },
      });
      return { bind: (...args) => exec(args), run: () => exec([]).run(), first: () => exec([]).first(), all: () => exec([]).all() };
    } },
  };
  const ctx = { waitUntil: (p) => promessas.push(p) };
  return { env, ctx, gravadas, esperar: async () => { while (promessas.length) await promessas.shift(); } };
}

test('busca por sentido sem resultado não vira lacuna enquanto a carga não terminou', async () => {
  const a = ambienteLacunaSentido(2000, 119916);
  await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=licen%C3%A7a%20para%20areia'), a.env, a.ctx);
  await a.esperar();
  assert.equal(a.gravadas.length, 0);
});

test('busca por sentido sem resultado vira lacuna com a carga completa', async () => {
  const a = ambienteLacunaSentido(119916, 119916);
  await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=licen%C3%A7a%20para%20areia'), a.env, a.ctx);
  await a.esperar();
  assert.equal(a.gravadas.length, 1);
  assert.equal(a.gravadas[0][2], 'sentido');
});

test('cron roda sempre na carga e só nos múltiplos de 10 min depois', async () => {
  assert.equal(deveSincronizar(Date.UTC(2026, 10, 29, 2, 10)), true);
  assert.equal(deveSincronizar(Date.UTC(2026, 10, 29, 2, 12)), false);
  let rodou = 0;
  const ctx = { promessas: [], waitUntil(p) { this.promessas.push(p); } };
  const env = (indexados, total) => ({
    AI: { async run(_m, { text }) { return { data: text.map(() => [1]) }; } },
    VECTORIZE: { async upsert() {}, async deleteByIds() {} },
    VECTORIZE_NORMAS: { async upsert() {}, async deleteByIds() {} },
    DB: { prepare(sql) {
      const exec = () => ({
        async run() { return {}; },
        async first() { return { completa: indexados >= total ? 1 : 0 }; },
        async all() { if (/LEFT JOIN vetores v/.test(sql)) rodou++; return { results: [] }; },
      });
      return { bind: () => exec(), run: () => exec().run(), first: () => exec().first(), all: () => exec().all() };
    }, async batch() {} },
  });
  const disparar = async (e, minuto) => { await worker.scheduled({ scheduledTime: Date.UTC(2026, 10, 29, 2, minuto) }, e, ctx); while (ctx.promessas.length) await ctx.promessas.shift(); };
  await disparar(env(10, 100), 12); // carga incompleta: roda fora do múltiplo de 10
  await disparar(env(100, 100), 12); // completa: pula
  await disparar(env(100, 100), 20); // completa, múltiplo de 10: roda
  assert.equal(rodou, 2);
});

test('âmbito citado: a norma cuja expressão cobre mais palavras da pergunta vem primeiro', () => {
  const cfg = prepararConfig({ normas: {
    'in-manancial': { uso: 'norma', ambito: ['manancial', 'loteamento manancial'] },
    'lei-loteamento': { uso: 'norma', ambito: ['loteamento', 'desmembramento'] },
  }, sinonimos: {} });
  const normas = [{ id: 1, legislacao_slug: 'in-manancial' }, { id: 2, legislacao_slug: 'lei-loteamento' }];
  const notas = new Map([[1, 0.5], [2, 0.6]]);
  const ordem = (q) => agruparPorNorma(normas, notas, [], cfg, ambitosCitados(q, cfg), q).normas.map((n) => n.legislacao_slug);
  assert.deepEqual(ordem('loteamento em manancial'), ['in-manancial', 'lei-loteamento']); // cobre 2 palavras contra 1
  assert.deepEqual(ordem('loteamento'), ['lei-loteamento']); // só a de loteamento é citada
  assert.deepEqual(ordem('desmembramento ou loteamento'), ['lei-loteamento']);
  assert.equal('_cobertura' in agruparPorNorma(normas, notas, [], cfg, ambitosCitados('loteamento', cfg)).normas[0], false);
});

test('primeiros lugares por tipo: decreto regulamentador, IN e lei; depois a pontuação', () => {
  const cfg = prepararConfig({ normas: {
    lei1: { grupo: 'lei' }, lei2: { grupo: 'lei' }, in1: { grupo: 'in' }, in2: { grupo: 'in' },
    dec1: { grupo: 'decreto_reg' }, res: {}, conama: { grupo: 'conama_cema' }, cema: { grupo: 'conama_cema' },
  }, sinonimos: {} });
  const item = (slug) => ({ legislacao_slug: slug, ambito_citado: ['x'], _cobertura: 1 });
  const ordem = (...slugs) => primeirosPorTipo(slugs.map(item), cfg).map((x) => x.legislacao_slug);
  // só leis e INs: 1º lei, 2º IN, depois a ordem da pontuação
  assert.deepEqual(ordem('res', 'lei2', 'in2', 'lei1', 'in1'), ['lei2', 'in2', 'res', 'lei1', 'in1']);
  // decreto, IN e lei: 1º decreto, 2º IN, 3º lei
  assert.deepEqual(ordem('lei1', 'in1', 'res', 'dec1', 'lei2'), ['dec1', 'in1', 'lei1', 'res', 'lei2']);
  // decreto e lei, sem IN: 1º decreto, 2º lei
  assert.deepEqual(ordem('lei1', 'res', 'dec1'), ['dec1', 'lei1', 'res']);
  // nenhum dos três: CONAMA e CEMA primeiro, na ordem que tinham
  assert.deepEqual(ordem('res', 'cema', 'conama'), ['cema', 'conama', 'res']);
});

test('primeiros lugares por tipo valem só no grupo de maior cobertura da pergunta', () => {
  const cfg = prepararConfig({ normas: { lei: { grupo: 'lei' }, inManancial: { grupo: 'in' } }, sinonimos: {} });
  const lista = [
    { legislacao_slug: 'inManancial', ambito_citado: ['loteamento manancial'], _cobertura: 2 },
    { legislacao_slug: 'lei', ambito_citado: ['loteamento'], _cobertura: 1 },
  ];
  assert.deepEqual(primeirosPorTipo(lista, cfg).map((x) => x.legislacao_slug), ['inManancial', 'lei']);
});

// ── Relações entre termos: equivalência, hierarquia (descida), relacionados e exceções ──
const cfgTermos = () => prepararConfig({
  normas: {
    'in-agrotoxico': { uso: 'norma', ambito: ['agrotoxico'] },
    'lei-fertilizante': { uso: 'norma', ambito: ['fertilizante'] },
    'in-agricola': { uso: 'norma', ambito: ['insumo agricola', 'agricola'] },
    'portaria-saude': { uso: 'norma', ambito: ['servico saude'] },
    'nr-clinica': { uso: 'norma', ambito: ['clinica'] },
  },
  sinonimos: { agrotoxico: ['defensivo agricola', 'defensivo'] },
  hierarquia: {
    termos_gerais: { 'insumo agricola': ['agrotoxico', 'fertilizante', 'graos'], 'servico saude': ['clinica'] },
    relacionados: { 'deposito rural': ['agrotoxico', 'graos'] },
    excecoes_sobe: { 'exames complementares': ['servico saude'] },
  },
});

test('equivalência vale pela expressão inteira e nos dois sentidos', () => {
  const cfg = cfgTermos();
  assert.deepEqual([...citacoesDaPergunta('defensivo agricola', cfg).diretos.keys()].sort(), ['in-agricola', 'in-agrotoxico']); // "agricola" foi digitada
  assert.deepEqual([...citacoesDaPergunta('defensivo', cfg).diretos.keys()], ['in-agrotoxico']);
  assert.deepEqual([...citacoesDaPergunta('agrotoxico', cfg).diretos.keys()], ['in-agrotoxico']); // não solta "agricola"
});

test('termo geral desce para os específicos, abaixo do próprio termo geral; irmãos não se puxam', () => {
  const cfg = cfgTermos();
  const c = citacoesDaPergunta('insumo agricola', cfg);
  assert.deepEqual([...c.diretos.keys()], ['in-agricola']);
  assert.deepEqual([...c.descida.keys()].sort(), ['in-agrotoxico', 'lei-fertilizante']);
  const normas = [{ id: 1, legislacao_slug: 'in-agrotoxico' }, { id: 2, legislacao_slug: 'in-agricola' }, { id: 3, legislacao_slug: 'lei-fertilizante' }];
  const r = agruparPorNorma(normas, new Map([[1, 0.9], [2, 0.5], [3, 0.8]]), [], cfg, c.diretos, 'insumo agricola', c.descida).normas;
  assert.deepEqual(r.map((n) => [n.legislacao_slug, n.via_termo_geral]), [['in-agricola', false], ['in-agrotoxico', true], ['lei-fertilizante', true]]);
  const especifico = citacoesDaPergunta('agrotoxico', cfg);
  assert.deepEqual([...especifico.diretos.keys(), ...especifico.descida.keys()], ['in-agrotoxico']); // nem fertilizante, nem o termo geral
});

test('termo específico sugere o termo geral, os irmãos e os relacionados, sem pô-los no resultado', () => {
  const cfg = cfgTermos();
  assert.deepEqual(citacoesDaPergunta('agrotoxico', cfg).sugestoes.sort(), ['fertilizante', 'graos', 'insumo agricola']);
  const c = citacoesDaPergunta('clinica veterinaria', cfg);
  assert.deepEqual([...c.diretos.keys()], ['nr-clinica']); // a norma de serviço de saúde não sobe
  assert.deepEqual(c.sugestoes, ['servico saude']);
  assert.deepEqual(citacoesDaPergunta('deposito rural', cfg).sugestoes, ['agrotoxico', 'graos']);
});

test('exceção decidida por Leo: exames complementares trazem as normas de serviço de saúde', () => {
  const cfg = cfgTermos();
  assert.deepEqual([...citacoesDaPergunta('exames complementares', cfg).diretos.keys()], ['portaria-saude']);
});

test('busca híbrida: a busca por palavra traz normas que o sentido não achou e entra na ordem pelo RRF', async () => {
  const chamadas = {};
  const env = ambienteSentido({
    chamadas,
    normasHits: [{ id: '1', score: 0.7 }, { id: '2', score: 0.66 }],
    palavra: [{ legislacao_id: 3, legislacao_slug: 'norma-sumidouro', ocorrencias: 4 }, { legislacao_id: 2, legislacao_slug: 'norma-b', ocorrencias: 1 }],
    normas: [{ id: 1, legislacao_slug: 'norma-a' }, { id: 2, legislacao_slug: 'norma-b' }, { id: 3, legislacao_slug: 'norma-sumidouro' }],
  });
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=sumidouro'), env)).json();
  // norma-b está nas duas listas (2º no sentido, 2º na palavra) e passa à frente; a norma-a, só com a nota de sentido, não entra
  assert.deepEqual(r.normas.map((n) => n.legislacao_slug), ['norma-b', 'norma-sumidouro']);
  assert.deepEqual(r.normas.find((n) => n.legislacao_slug === 'norma-sumidouro').por_palavra, { posicao: 1, ocorrencias: 4, na_sumula: false });
  const fts = chamadas.sql.find((c) => /dispositivos_fts MATCH/.test(c.sql));
  assert.equal(fts.args[0], 'sumidouro OR sumidouros'); // a mesma expressão da consulta simples
});

// ── Calibração de termos (levantamento de dados) ──
test('sorteio de termos por faixa de semelhança: alta, média e baixa, sem os termos da pergunta', () => {
  // como no vocabulário real: muitos termos distantes (0,30 a 0,44) e poucos próximos
  const notas = [
    ...Array.from({ length: 40 }, (_, i) => ({ termo: `distante ${i}`, nota: 0.3 + (i % 15) * 0.01 })),
    ...[0.5, 0.52, 0.55, 0.6, 0.65, 0.75, 0.8, 0.85].map((nota, i) => ({ termo: `proximo ${i}`, nota })),
  ];
  notas.push({ termo: 'loteamento', nota: 0.99 }); // está na pergunta: fica de fora
  const r = sortearTermos(notas, 'loteamento urbano', undefined, () => 0);
  assert.equal(r.termos.length, 5);
  assert.ok(!r.termos.some((t) => t.termo === 'loteamento'));
  assert.ok(r.termos.some((t) => t.faixa === 'alta') && r.termos.some((t) => t.faixa === 'media') && r.termos.some((t) => t.faixa === 'baixa'));
  for (const t of r.termos) {
    if (t.faixa === 'alta') assert.ok(t.nota >= r.media + 2 * r.desvio - 1e-3);
    if (t.faixa === 'baixa') assert.ok(t.nota >= r.media - 1e-3 && t.nota < r.media + r.desvio + 1e-3);
  }
  assert.ok(r.termos.every((t, i, a) => !i || a[i - 1].nota >= t.nota)); // da mais alta para a mais baixa
});

test('vetor do termo quantizado em 8 bits mantém o cosseno', () => {
  const v = Array.from({ length: 1024 }, (_, i) => Math.sin(i));
  const w = Array.from({ length: 1024 }, (_, i) => Math.sin(i) + 0.3 * Math.cos(i * 3));
  assert.ok(Math.abs(cosseno(Array.from(desquantizar(quantizar(v))), w) - cosseno(v, w)) < 0.01);
});

test('/api/calibrar-termos exige o token e grava só respostas válidas', async () => {
  const chamadas = [];
  const db = { prepare(sql) { const o = { bind: (...args) => ({ ...o, args }), async run() { chamadas.push(sql); return {}; }, async all() { return { results: [] }; } }; return o; },
    async batch(lista) { chamadas.push(...lista.map((x) => x.args)); return []; } };
  const env = { DB: db, LACUNAS_TOKEN: 'segredo' };
  const sem = await worker.fetch(new Request('https://biblioteca.test/api/calibrar-termos?q=x'), env);
  assert.equal(sem.status, 404);
  const corpo = { pergunta: 'deposito rural', modo: 'sentido', respostas: [
    { termo: 'armazenamento de graos', nota: 0.71, faixa: 'alta', relacao: 'parecido' },
    { termo: 'silo', nota: 0.6, faixa: 'media', relacao: 'inventada' }, // relação inválida: descartada
  ] };
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/calibrar-termos?token=segredo', { method: 'POST', body: JSON.stringify(corpo) }), env)).json();
  assert.equal(r.gravadas, 1);
  assert.deepEqual(chamadas.at(-1), ['deposito rural', 'sentido', 'armazenamento de graos', 0.71, 'alta', 'parecido']);
});

test('busca híbrida: termos na súmula pesam muito mais que nos dispositivos', async () => {
  const env = ambienteSentido({
    normasHits: [{ id: '1', score: 0.7 }, { id: '2', score: 0.66 }],
    // a norma 1 é a 1ª no sentido e a 1ª por palavra nos dispositivos; a 3 só tem os termos na súmula
    palavra: [{ legislacao_id: 1, legislacao_slug: 'norma-a', ocorrencias: 9 }],
    sumulas: [{ id: 3, ementa: 'Dispõe sobre o sumidouro.' }, { id: 2, ementa: 'Trata de fossa e de sumidouro em geral.' }, { id: 4, ementa: 'Outro assunto.' }],
    normas: [{ id: 1, legislacao_slug: 'norma-a' }, { id: 2, legislacao_slug: 'norma-b' }, { id: 3, legislacao_slug: 'norma-sumula' }],
  });
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=sumidouros'), env)).json();
  // súmula com peso 3: norma-b (2ª na súmula + 2ª no sentido) e norma-sumula (1ª na súmula) passam à
  // frente da norma-a, que é a 1ª no sentido e nos dispositivos, mas não tem o termo na súmula
  assert.deepEqual(r.normas.map((n) => n.legislacao_slug), ['norma-b', 'norma-sumula', 'norma-a']);
  assert.equal(r.normas[1].por_palavra.na_sumula, true);
  assert.equal(r.normas[2].por_palavra.na_sumula, false);
});

// ── Auditoria do dicionário (10/12/2026), prioridade A ──
const cfgAuditoria = () => prepararConfig({
  normas: {
    'lei-parcelamento': { uso: 'norma', ambito: ['parcelamento do solo', 'loteamento', 'desmembramento'] },
    'in-loteamento': { uso: 'norma', ambito: ['loteamento'] },
    'res-solo-contaminado': { uso: 'norma', ambito: ['contaminacao do solo'] },
    'in-manancial': { uso: 'norma', ambito: ['manancial', 'loteamento manancial'] },
    'portaria-saude': { uso: 'norma', ambito: ['servico saude'] },
    'res-hospital': { uso: 'norma', ambito: ['hospital'] },
    'nr-perfuro': { uso: 'norma', ambito: ['perfurocortante'] },
    'res-grupo-e': { uso: 'norma', ambito: ['grupo e'] }, // rótulo curto, sem qualificação
    'portaria-pgr': { uso: 'norma', ambito: ['pgr'] },
    'in-cras': { uso: 'norma', ambito: ['cras'] },
    'in-cra': { uso: 'norma', ambito: ['cra'] },
  },
  sinonimos: { perfurocortante: ['residuo grupo e'] },
  hierarquia: {
    termos_gerais: { 'parcelamento solo': ['loteamento', 'desmembramento'], 'servico saude': ['hospital', 'posto saude'] },
    excecoes_sobe: { 'exames complementares': ['servico saude'], 'posto saude': ['servico saude'] },
  },
});
const chaves = (m) => [...m.keys()].sort();

test('M1: exceção sobe para o termo geral, mas não desce para os irmãos', () => {
  const cfg = cfgAuditoria();
  for (const q of ['exames complementares', 'posto de saude']) {
    const c = citacoesDaPergunta(q, cfg);
    assert.deepEqual(chaves(c.diretos), ['portaria-saude'], q);
    assert.deepEqual(chaves(c.descida), [], q); // nada de hospital
  }
  assert.deepEqual(chaves(citacoesDaPergunta('servico de saude', cfg).descida), ['res-hospital']); // termo geral digitado desce
});

test('M2: palavras espalhadas não formam expressão presa a outra expressão contígua', () => {
  const cfg = cfgAuditoria();
  assert.deepEqual(chaves(citacoesDaPergunta('parcelamento de multa por contaminacao do solo', cfg).diretos), ['res-solo-contaminado']);
  assert.ok(citacoesDaPergunta('parcelamento do solo', cfg).diretos.has('lei-parcelamento'));
  assert.ok(citacoesDaPergunta('loteamento em area de manancial', cfg).diretos.get('in-manancial').includes('loteamento manancial')); // lacuna permitida
});

test('M3: letra isolada depois de "grupo" faz parte do rótulo', () => {
  const cfg = cfgAuditoria();
  assert.deepEqual(chaves(citacoesDaPergunta('grupo de trabalho', cfg).diretos), []);
  assert.deepEqual(chaves(citacoesDaPergunta('grupo de risco', cfg).diretos), []);
  assert.deepEqual(chaves(citacoesDaPergunta('residuos do grupo E', cfg).diretos), ['nr-perfuro', 'res-grupo-e']);
});

test('M4: siglas não viram outras siglas pelo radical', () => {
  const cfg = cfgAuditoria();
  assert.deepEqual(chaves(citacoesDaPergunta('PGRS', cfg).diretos), []);
  assert.deepEqual(chaves(citacoesDaPergunta('PGR', cfg).diretos), ['portaria-pgr']);
  assert.deepEqual(chaves(citacoesDaPergunta('CRAS', cfg).diretos), ['in-cras']);
  assert.deepEqual(chaves(citacoesDaPergunta('CRA', cfg).diretos), ['in-cra']);
});

test('parcelamento do solo é termo geral; loteamento e desmembramento são irmãos', () => {
  const cfg = cfgAuditoria();
  const lot = citacoesDaPergunta('loteamento', cfg);
  assert.deepEqual(chaves(lot.diretos), ['in-loteamento', 'lei-parcelamento']);
  assert.deepEqual(lot.sugestoes.sort(), ['desmembramento', 'parcelamento solo']);
  assert.deepEqual(chaves(citacoesDaPergunta('desmembramento', cfg).diretos), ['lei-parcelamento']); // não vira loteamento
  const geral = citacoesDaPergunta('parcelamento do solo', cfg);
  assert.deepEqual(chaves(geral.diretos), ['lei-parcelamento']);
  assert.deepEqual(chaves(geral.descida), ['in-loteamento']); // desce para o específico, abaixo do geral
});

// ── "Especifique:" antes da busca por sentido ──
test('especificar: termos que contêm o digitado e termos com relação de sentido; nada se o termo é único', () => {
  const cfg = prepararConfig({
    vocabulario: ['loteamento', 'loteamento manancial', 'parcelamento solo', 'parcelamento do solo', 'desmembramento', 'zoologico', 'exames complementares'],
    hierarquia: { termos_gerais: { 'parcelamento solo': ['loteamento', 'desmembramento'] }, excecoes_sobe: { 'exames complementares': ['servico saude'] } },
  });
  // o próprio termo primeiro, depois os que o contêm, depois termo geral e irmão
  assert.deepEqual(termosParaEspecificar('loteamento', cfg), ['loteamento', 'loteamento manancial', 'parcelamento do solo', 'desmembramento']);
  assert.deepEqual(termosParaEspecificar('parcelamento', cfg), ['parcelamento do solo']); // grafia mais longa
  assert.deepEqual(termosParaEspecificar('zoologico', cfg), []); // só o próprio termo: busca direto
  assert.deepEqual(termosParaEspecificar('exames complementares', cfg), []);
  assert.deepEqual(termosParaEspecificar('assunto sem relacao', cfg), []);
});

test('/api/especificar devolve as opções sem gerar vetor', async () => {
  const chamadas = {};
  const env = ambienteSentido({ chamadas, config: { normas: {}, sinonimos: {}, vocabulario: ['loteamento', 'loteamento manancial'] } });
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/especificar?q=loteamento'), env)).json();
  assert.deepEqual(r.opcoes, ['loteamento', 'loteamento manancial']);
  assert.equal(chamadas.ai.length, 0);
});

// ── Normas auxiliares fora das buscas ──
test('normas auxiliares (só alteram outras) ficam fora da busca simples, avançada e por sentido', async () => {
  const chamadas = {};
  const env = ambienteSentido({ chamadas, config: { normas: {}, sinonimos: {}, auxiliares: ['decreto-que-so-altera'] } });
  await worker.fetch(new Request('https://biblioteca.test/api/buscar?q=efluentes&agrupar=norma'), env);
  await worker.fetch(new Request('https://biblioteca.test/api/buscar?q=efluentes&modo=avancado&agrupar=norma'), env);
  await worker.fetch(new Request('https://biblioteca.test/api/buscar?q=efluentes&modo=sentido'), env);
  const consultas = chamadas.sql.filter((c) => /dispositivos_fts MATCH|FROM legislacoes l/.test(c.sql));
  assert.ok(consultas.length >= 3);
  for (const c of consultas) {
    assert.match(c.sql, /l\.slug NOT IN \(SELECT value FROM json_each\(\?\)\)/);
    assert.ok(c.args.includes(JSON.stringify(['decreto-que-so-altera'])));
  }
});

// D1 de verdade (SQLite em memória): a resposta depende do SQL, não de um mock.
function cargaCom({ dispositivos, vetores, normas = [1], vetoresNormas = [1] }) {
  const db = new DatabaseSync(':memory:');
  db.exec('CREATE TABLE dispositivos (id INTEGER PRIMARY KEY); CREATE TABLE legislacoes (id INTEGER PRIMARY KEY)');
  const DB = {
    prepare: (sql) => ({
      async run() { db.prepare(sql).run(); return {}; },
      async first() { return db.prepare(sql).get() ?? null; },
    }),
  };
  return async () => {
    await cargaCompleta({ DB }); // cria as tabelas de vetores
    for (const [tabela, coluna, ids] of [['dispositivos', 'id', dispositivos], ['legislacoes', 'id', normas]]) {
      for (const id of ids) db.prepare(`INSERT INTO ${tabela} (${coluna}) VALUES (?)`).run(id);
    }
    for (const id of vetores) db.prepare("INSERT INTO vetores (dispositivo_id, assinatura) VALUES (?, 's')").run(id);
    for (const id of vetoresNormas) db.prepare("INSERT INTO vetores_normas (legislacao_id, assinatura) VALUES (?, 's')").run(id);
    return cargaCompleta({ DB });
  };
}

test('cargaCompleta cria as tabelas de vetores já com os índices, e rodar de novo não dá erro', async () => {
  const db = new DatabaseSync(':memory:');
  db.exec('CREATE TABLE dispositivos (id INTEGER PRIMARY KEY); CREATE TABLE legislacoes (id INTEGER PRIMARY KEY)');
  const DB = { prepare: (sql) => ({ async run() { db.prepare(sql).run(); return {}; }, async first() { return db.prepare(sql).get() ?? null; } }) };
  await cargaCompleta({ DB });
  await cargaCompleta({ DB });
  const indices = db.prepare("SELECT name FROM sqlite_master WHERE type = 'index' ORDER BY name").all().map((i) => i.name);
  assert.deepEqual(indices, ['idx_vetores_dispositivo_id', 'idx_vetores_normas_legislacao_id']);
});

test('cargaCompleta: todo dispositivo e toda norma com vetor, sem sobras', async () => {
  assert.equal(await cargaCom({ dispositivos: [1, 2], vetores: [1, 2] })(), true);
});

test('cargaCompleta: logo após a recarga do D1 (só vetores antigos) a carga não está completa', async () => {
  assert.equal(await cargaCom({ dispositivos: [3, 4], vetores: [1, 2] })(), false);
});

test('cargaCompleta: vetores antigos não compensam dispositivos sem vetor', async () => {
  assert.equal(await cargaCom({ dispositivos: [3, 4], vetores: [1, 2, 3] })(), false);
});

test('cargaCompleta: tudo indexado mas com vetor antigo a apagar ainda não está completa', async () => {
  assert.equal(await cargaCom({ dispositivos: [3, 4], vetores: [1, 3, 4] })(), false);
});

test('cargaCompleta: norma sem vetor não é compensada pelos dispositivos', async () => {
  assert.equal(await cargaCom({ dispositivos: [1], vetores: [1], normas: [7, 8], vetoresNormas: [5, 7] })(), false);
});


test('número com ponto de milhar mantém a norma na faixa de título', () => {
  assert.equal(faixaDaNorma([['lei'], ['21023'], ['2022']], 'Lei Estadual nº 21.023/2022', ''), 1);
  assert.equal(faixaDaNorma([['lei'], ['21023'], ['2022']], 'Lei Estadual nº 21023/2022', ''), 1);
  assert.equal(faixaDaNorma([['21024']], 'Lei Estadual nº 21.023/2022', ''), 3);
});

// ── Pesos das tags (Leo, 30/12/2026): súmula ou nota verde 4, definição 3, tag 2, considerando 1, somados ──
const cfgPesos = (normas = {}) => ({
  normas,
  sinonimos: {},
  tags: {
    'area-contaminada': { formas: ['area contaminada', 'solo contaminado'], pesos: { conama420: 7, lei12305: 5, in65: 2, lei6938: 1 } },
    efluente: { formas: ['efluente'], pesos: { conama520: 9, in65: 2 } },
  },
});

test('pesos das tags: o texto digitado cita a tag pelas palavras dela ou por expressão equivalente', () => {
  const cfg = prepararConfig(cfgPesos());
  assert.deepEqual(tagsCitadas('posto com áreas contaminadas', cfg), ['area-contaminada']);
  assert.deepEqual(tagsCitadas('encontrei solo contaminado e lançamento de efluentes', cfg), ['area-contaminada', 'efluente']);
  assert.deepEqual(tagsCitadas('área rural', cfg), []);
  assert.deepEqual(tagsCitadas('efluente', prepararConfig()), []); // configuração antiga, sem as tags
});

test('pesos das tags: somam-se entre as tags citadas', () => {
  const p = pesosDaPergunta('efluente em área contaminada', prepararConfig(cfgPesos()));
  assert.deepEqual(p.get('in65'), { soma: 4, tags: { 'area-contaminada': 2, efluente: 2 } });
  assert.equal(p.get('conama520').soma, 9);
});

test('pesos das tags ordenam a busca por sentido e trazem quem trata do assunto ou o define', async () => {
  const chamadas = {};
  const env = ambienteSentido({
    chamadas,
    config: cfgPesos({ lei12305: { uso: 'dispositivo', ambito: [] } }),
    normasHits: [{ id: '3', score: 0.8 }, { id: '4', score: 0.7 }, { id: '1', score: 0.5 }, { id: '2', score: 0.45 }],
    normas: [{ id: 3, legislacao_slug: 'in65' }, { id: 4, legislacao_slug: 'outra' }, { id: 2, legislacao_slug: 'lei12305' }, { id: 1, legislacao_slug: 'conama420' }],
  });
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=area%20contaminada'), env)).json();
  assert.deepEqual(r.normas.map((n) => [n.legislacao_slug, n.peso_tags]), [['conama420', 7], ['lei12305', 5], ['in65', 2]]);
  // corte p·x >= 0,3 (Leo, 31/12/2026): a in65 (1,6) fica; a 'outra' (sem peso, 0) não aparece
  assert.equal(r.corte_produto, 0.3);
  assert.equal(r.total, 3);
  assert.deepEqual(r.normas[0].tags_citadas, { 'area-contaminada': 7 });
  // só a soma de 3 ou mais (súmula, nota verde ou definição) põe a norma no resultado
  assert.deepEqual(JSON.parse(chamadas.sql.find((c) => SQL_NORMAS.test(c.sql)).args[1]).sort(), ['conama420', 'lei12305']);
});

test('pesos das tags: a tag específica vence a geral contida nela; a ampla não traz norma', () => {
  const cfg = prepararConfig({ tags: {
    combustivel: { formas: ['combustivel'], pesos: { anp: 9 } },
    'posto-combustivel': { formas: ['posto combustivel'], pesos: { conama273: 7 } },
    industria: { formas: ['industria', 'industrial'], pesos: { lei: 4 }, ampla: true },
    efluente: { formas: ['efluente'], pesos: { conama520: 9 } },
  } });
  assert.deepEqual(tagsCitadas('posto de combustível', cfg), ['posto-combustivel']);
  assert.deepEqual(tagsCitadas('combustível para posto', cfg), ['posto-combustivel']);
  assert.deepEqual(tagsCitadas('combustível', cfg), ['combustivel']);
  assert.deepEqual([...pesosDaPergunta('efluente industrial', cfg).keys()], ['conama520']); // a ampla nem conta
  const so = pesosDaPergunta('atividade industrial', cfg);
  assert.deepEqual(so.get('lei'), { soma: 4, tags: { industria: 4 }, ampla: true }); // ordena, mas não entra
  assert.deepEqual(agruparPorNorma([{ id: 1, legislacao_slug: 'lei' }], new Map(), [], cfg, new Map(), 'atividade industrial', new Map(), { pesos: so }).normas, []);
});

test('súmula com o assunto vale como âmbito citado; quem cobre mais palavras digitadas continua antes', () => {
  const cfg = prepararConfig({
    normas: { portaria: { uso: 'norma', ambito: ['efluente'] }, in29: { uso: 'norma', ambito: ['loteamento manancial'] }, lei: { uso: 'dispositivo', ambito: [] } },
    tags: { efluente: { formas: ['efluente'], pesos: { conama520: 9, lei: 5 }, sumula: ['conama520'] }, manancial: { formas: ['manancial'], pesos: { decreto: 9, in29: 2 }, sumula: ['decreto'] } },
  });
  const ordem = (q, ...slugs) => agruparPorNorma(slugs.map((s, id) => ({ id, legislacao_slug: s })), new Map(), [], cfg, ambitosCitados(q, cfg), q, new Map(), { pesos: pesosDaPergunta(q, cfg) }).normas.map((n) => n.legislacao_slug);
  assert.deepEqual(ordem('efluente', 'lei', 'portaria', 'conama520'), ['conama520', 'portaria', 'lei']);
  assert.deepEqual(ordem('loteamento em manancial', 'decreto', 'in29'), ['in29', 'decreto']); // regra 3
});

test('primeiros lugares por tipo não promovem norma de peso muito menor', () => {
  const cfg = prepararConfig({ normas: { lei: { grupo: 'lei' }, in1: { grupo: 'in' } } });
  const item = (slug, peso_tags, _assunto) => ({ legislacao_slug: slug, ambito_citado: [], peso_tags, _assunto });
  const ordem = (...x) => primeirosPorTipo(x, cfg).map((n) => n.legislacao_slug);
  assert.deepEqual(ordem(item('res', 9, true), item('in1', 6, true), item('lei', 4, true)), ['in1', 'res', 'lei']);
  // a lei que só define o assunto (3 da definição + 2 da tag) não passa à frente de quem trata dele
  assert.deepEqual(ordem(item('res', 10, true), item('lei', 5, false)), ['res', 'lei']);
  // sem norma que trate do assunto pela súmula, vale a regra 4 como antes
  assert.deepEqual(ordem(item('in1', 6, false), item('lei', 2, false)), ['lei', 'in1']);
});

test('nota unificada (Leo, 31/12/2026): n(x, p) = 2 / (1 + exp(-p x / 2)) - 1', () => {
  assert.equal(notaUnificada(0.51, 9), 2 / (1 + Math.exp(-9 * 0.51 / 2)) - 1);
  assert.equal(notaUnificada(0.8, 0), 0); // sem peso
  assert.equal(notaUnificada(null, 9), 0); // norma ainda sem vetor: x = 0
});

test('a nota unificada ordena as normas de mesmo grupo e vem na resposta', () => {
  const cfg = prepararConfig({ tags: { efluente: { formas: ['efluente'], pesos: { a: 6, b: 5, c: 4 }, sumula: ['a', 'b', 'c'] } } });
  const normas = ['a', 'b', 'c'].map((s, id) => ({ id, legislacao_slug: s }));
  const r = agruparPorNorma(normas, new Map([[0, 0.4], [1, 0.6], [2, 0.5]]), [], cfg, new Map(), 'efluente', new Map(), { pesos: pesosDaPergunta('efluente', cfg), rrf: new Map() }).normas;
  assert.deepEqual(r.map((n) => [n.legislacao_slug, n.nota, n.nota_unificada]), [['b', 0.6, 0.635], ['a', 0.4, 0.537], ['c', 0.5, 0.462]]);
});

test('corte p·x >= 0,3: sai a norma sem peso ou de produto menor; a de âmbito citado (peso 2) fica (Leo, 31/12/2026)', () => {
  const cfg = prepararConfig({
    normas: { rdc: { uso: 'norma', ambito: ['clinica'] }, a: { uso: 'norma', ambito: ['efluente'] } },
    tags: { efluente: { formas: ['efluente'], pesos: { a: 6 }, sumula: ['a'] } },
  });
  const ver = (q, c = cfg) => agruparPorNorma(['a', 'rdc', 'x'].map((s, id) => ({ id, legislacao_slug: s })), new Map([[0, 0.5], [1, 0.5], [2, 0.9]]), [], c, ambitosCitados(q, c), q, new Map(), { pesos: pesosDaPergunta(q, c) }).normas.map((n) => [n.legislacao_slug, n.peso_tags, n.nota_unificada]);
  assert.deepEqual(ver('clinica'), [['rdc', 2, 0.245]]); // x passa da nota de sentido, mas não tem peso
  assert.deepEqual(ver('efluente'), [['a', 6, 0.635]]); // o âmbito não soma a quem já tem peso
  assert.deepEqual(ver('assunto sem tag'), []);
  // o limite: 1 × 0,3 fica (menor que 0,3 é que sai); 1 × 0,29 sai
  const um = prepararConfig({ tags: { efluente: { formas: ['efluente'], pesos: { a: 1, b: 1 }, sumula: [] } } });
  const hibrida = { pesos: pesosDaPergunta('efluente', um), palavra: new Map([[0, { posicao: 1, ocorrencias: 1 }], [1, { posicao: 2, ocorrencias: 1 }]]) };
  assert.deepEqual(agruparPorNorma(['a', 'b'].map((s, id) => ({ id, legislacao_slug: s })), new Map([[0, 0.3], [1, 0.29]]), [], um, new Map(), 'efluente', new Map(), hibrida).normas.map((n) => n.legislacao_slug), ['a']);
});

test('os vetores das normas são pedidos em lotes de 20 (limite do Vectorize)', async () => {
  const chamadas = {};
  const slugs = Array.from({ length: 30 }, (_, i) => `n${i}`);
  const env = ambienteSentido({
    chamadas,
    config: { normas: {}, sinonimos: {}, tags: { efluente: { formas: ['efluente'], pesos: Object.fromEntries(slugs.map((s) => [s, 6])), sumula: slugs } } },
    normas: slugs.map((s, i) => ({ id: i + 1, legislacao_slug: s })),
    guardados: slugs.map((s, i) => ({ id: String(i + 1), values: [1, 0, 0] })),
  });
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=efluente'), env)).json();
  assert.deepEqual(chamadas.getByIds.map((l) => l.length), [20, 10]);
  assert.ok(r.normas.every((n) => n.nota === 1));
});

test('sem o corte de 0,65: norma de peso baixo e nota de sentido abaixo dele entra pelo produto p·x (Leo, 31/12/2026)', async () => {
  const env = ambienteSentido({
    config: { normas: {}, sinonimos: {}, tags: { efluente: { formas: ['efluente'], pesos: { conama393: 2, leiGeral: 1 }, sumula: [] } } },
    normasHits: [{ id: '1', score: 0.45 }, { id: '2', score: 0.29 }, { id: '3', score: 0.64 }],
    normas: [{ id: 1, legislacao_slug: 'conama393' }, { id: 2, legislacao_slug: 'leiGeral' }, { id: 3, legislacao_slug: 'semPeso' }],
  });
  const r = await (await worker.fetch(new Request('https://biblioteca.test/api/buscar?modo=sentido&q=efluente'), env)).json();
  assert.deepEqual(r.normas.map((n) => [n.legislacao_slug, n.peso_tags, n.nota]), [['conama393', 2, 0.45]]);
});
