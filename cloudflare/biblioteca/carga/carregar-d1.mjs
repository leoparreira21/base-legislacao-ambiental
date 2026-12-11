#!/usr/bin/env node
// ============================================================
// Carga do D1 (banco `legislacao-ambiental` da consulta no texto).
//
// Rodado pelo workflow implantar-biblioteca.yml a cada push no main (carregar.sh).
// Carrega só o que mudou desde a última carga:
//   1. lê no D1 (tabela carga_d1) o commit da última carga completa;
//   2. compara esse commit com o atual (git diff em html/ e normas/);
//   3. norma com html/<slug>.html e normas/<slug>.md → apaga e grava de novo;
//      norma que sumiu (removida ou renomeada) → apaga do D1;
//   4. confere também a lista: norma da base que falta no D1 entra junto;
//   5. só depois de tudo dar certo grava o commit atual em carga_d1.
// Uma rodada cancelada ou com falha não avança o commit, e a próxima refaz.
//
// Uso (na raiz do repositório):
//   node cloudflare/biblioteca/carga/carregar-d1.mjs [opções]
//     --dry-run       mostra o que faria, sem gravar (sem token, não lê o D1)
//     --base <sha>    commit de comparação quando o D1 ainda não tem o da última carga
//     --slugs a,b     carrega só essas normas
//     --todas         recarrega todas as normas da base
//     --conferir      compara cada norma com o D1 (dispositivos e metadados) e recarrega
//                     as diferentes; automático quando o D1 não tem a última carga
//     --repo <pasta>  raiz do repositório (padrão: pasta atual)
// Variáveis: CF_API_TOKEN (D1 edição), CF_ACCOUNT_ID e, opcional, CF_D1_DATABASE_ID
// (padrão: o database_id do cloudflare/biblioteca/wrangler.jsonc).
// ============================================================

import { readFile, readdir, appendFile } from 'node:fs/promises';
import { existsSync, readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { execFileSync } from 'node:child_process';
import { parseNorma, metadadosDoMarkdown } from './lib/parser.mjs';
import { SQL_ESTADO, apagarNorma, gravarNorma, clienteRest } from './lib/sql.mjs';

const CHAVE_COMMIT = 'commit';

export function lerArgs(argv) {
  const args = { dryRun: false, base: null, slugs: null, todas: false, conferir: false, repo: '.' };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--dry-run') args.dryRun = true;
    else if (a === '--todas') args.todas = true;
    else if (a === '--conferir') args.conferir = true;
    else if (a === '--base') args.base = argv[++i] || null;
    else if (a === '--slugs') args.slugs = (argv[++i] || '').split(',').map((s) => s.trim()).filter(Boolean);
    else if (a === '--repo') args.repo = argv[++i] || '.';
    else throw new Error(`opção desconhecida: ${a}`);
  }
  if (args.base && /^0+$/.test(args.base)) args.base = null; // push que cria o branch
  return args;
}

function git(repo, ...args) {
  return execFileSync('git', ['-C', repo, ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
}

/** Garante que o commit existe no clone (o checkout do Actions é raso). */
function garantirCommit(repo, sha) {
  try {
    git(repo, 'cat-file', '-e', `${sha}^{commit}`);
    return true;
  } catch { /* falta buscar */ }
  try {
    git(repo, 'fetch', '--quiet', '--depth=1', 'origin', sha);
    git(repo, 'cat-file', '-e', `${sha}^{commit}`);
    return true;
  } catch {
    return false;
  }
}

/**
 * Slugs tocados entre dois commits. Conta como norma o .md de normas/ (primeiro
 * nível) e o .html de html/; página de html/ sem .md (index.html) não é norma.
 * @returns {{html: Set<string>, md: Set<string>}}
 */
export function slugsDoDiff(repo, base, head) {
  const saida = git(repo, 'diff', '--name-only', '--no-renames', base, head, '--', 'html', 'normas');
  const html = new Set();
  const md = new Set();
  for (const caminho of saida.split('\n').filter(Boolean)) {
    let m;
    if ((m = caminho.match(/^html\/([^/]+)\.html$/))) html.add(m[1]);
    else if ((m = caminho.match(/^normas\/([^/]+)\.md$/))) md.add(m[1]);
  }
  return { html, md };
}

/** Normas da base: html/<slug>.html com normas/<slug>.md. */
export async function normasDaBase(repo) {
  const htmls = new Set((await readdir(join(repo, 'html')))
    .filter((f) => f.endsWith('.html')).map((f) => f.slice(0, -5)));
  const mds = (await readdir(join(repo, 'normas'))).filter((f) => f.endsWith('.md')).map((f) => f.slice(0, -3));
  return new Set(mds.filter((s) => htmls.has(s)));
}

export async function lerNorma(repo, slug) {
  const html = await readFile(join(repo, 'html', `${slug}.html`), 'utf8');
  const md = await readFile(join(repo, 'normas', `${slug}.md`), 'utf8');
  return parseNorma(html, slug, metadadosDoMarkdown(md, slug));
}

const SQL_CONFERIR = `SELECT l.slug, l.nome, l.ementa, l.situacao, l.revogado, l.tags, l.apelido,
       l.atividades, l.orgao, count(d.id) AS n, coalesce(sum(length(d.texto)), 0) AS c
  FROM legislacoes l LEFT JOIN dispositivos d ON d.legislacao_id = l.id
 GROUP BY l.id`;

/** Impressão digital da norma para comparar a base com o D1. */
export function impressao(x) {
  const v = (a) => (a === null || a === undefined ? '' : String(a));
  return [x.nome, x.ementa, x.situacao, x.revogado, x.tags, x.apelido, x.atividades, x.orgao, x.n, x.c]
    .map(v).join('\u0001');
}

/** Normas da base cujo conteúdo no D1 é diferente (ou que estão duplicadas lá). */
async function conferir(repo, base, cliente) {
  const noD1 = new Map();
  const duplicadas = new Set();
  for (const l of await cliente.consultar(SQL_CONFERIR)) {
    if (noD1.has(l.slug)) duplicadas.add(l.slug);
    noD1.set(l.slug, impressao(l));
  }
  const diferentes = new Set();
  for (const slug of base) {
    if (!noD1.has(slug)) continue; // a que falta entra de qualquer jeito
    const leg = await lerNorma(repo, slug);
    const local = impressao({ ...leg, n: leg.dispositivos.length,
      c: leg.dispositivos.reduce((s, d) => s + d.texto.length, 0) });
    if (duplicadas.has(slug) || local !== noD1.get(slug)) diferentes.add(slug);
  }
  return diferentes;
}

/**
 * Decide o que carregar e o que apagar.
 * @returns {{carregar: string[], apagar: string[], sobrando: string[], origem: string}}
 */
export function planejar({ base, tocadas, slugsD1, todas, slugs, diferentes = null }) {
  const carregar = new Set();
  const apagar = new Set();
  let origem;

  if (slugs) {
    origem = `normas pedidas (${slugs.length})`;
    for (const s of slugs) (base.has(s) ? carregar : apagar).add(s);
  } else if (todas) {
    origem = 'recarga de todas as normas';
    for (const s of base) carregar.add(s);
  } else {
    origem = tocadas ? 'diferença desde a última carga' : 'sem commit de comparação';
    if (tocadas) {
      for (const s of [...tocadas.html, ...tocadas.md]) if (base.has(s)) carregar.add(s);
      // .md removido ou renomeado: a norma sai do D1
      for (const s of tocadas.md) if (!base.has(s) && (!slugsD1 || slugsD1.has(s))) apagar.add(s);
    }
  }

  // Conferência: norma cujo conteúdo no D1 difere do da base.
  if (diferentes) {
    for (const s of diferentes) carregar.add(s);
    origem += ` + conferência com o D1 (${diferentes.size} diferentes)`;
  }

  // Norma da base que falta no D1 entra sempre (rodada perdida, carga inicial).
  if (slugsD1) for (const s of base) if (!slugsD1.has(s)) carregar.add(s);

  // No D1 sem estar na base e sem ter sido removida agora: só avisa.
  const sobrando = slugsD1 ? [...slugsD1].filter((s) => !base.has(s) && !apagar.has(s)).sort() : [];

  return { carregar: [...carregar].sort(), apagar: [...apagar].sort(), sobrando, origem };
}

async function resumoActions(linhas) {
  if (process.env.GITHUB_STEP_SUMMARY) {
    await appendFile(process.env.GITHUB_STEP_SUMMARY, linhas.join('\n') + '\n');
  }
}

export async function executar(args, { cliente = null, log = console.log } = {}) {
  const repo = resolve(args.repo);
  const head = git(repo, 'rev-parse', 'HEAD');
  const base = await normasDaBase(repo);

  // Estado no D1
  let commitAnterior = null;
  let slugsD1 = null;
  if (cliente) {
    if (!args.dryRun) await cliente.consultar(SQL_ESTADO);
    try {
      const linhas = await cliente.consultar('SELECT valor FROM carga_d1 WHERE chave = ?', [CHAVE_COMMIT]);
      commitAnterior = linhas[0]?.valor || null;
    } catch (err) {
      if (!/no such table/i.test(err.message)) throw err; // dry-run antes da 1ª carga
    }
    const linhas = await cliente.consultar('SELECT slug FROM legislacoes');
    slugsD1 = new Set(linhas.map((l) => l.slug));
  }

  // Normas tocadas desde a última carga (ou desde --base, na primeira)
  let tocadas = null;
  let comparacao = commitAnterior || args.base;
  if (!args.todas && !args.slugs && comparacao) {
    if (comparacao === head) {
      tocadas = { html: new Set(), md: new Set() };
    } else if (garantirCommit(repo, comparacao)) {
      tocadas = slugsDoDiff(repo, comparacao, head);
    } else {
      log(`⚠ commit ${comparacao} não encontrado; carrego só as normas que faltam no D1.`);
      comparacao = null;
    }
  }

  let diferentes = null;
  if (cliente && !args.todas && !args.slugs && (args.conferir || !commitAnterior)) {
    log('Conferindo cada norma da base com o D1...');
    diferentes = await conferir(repo, base, cliente);
  }

  const plano = planejar({ base, tocadas, slugsD1, todas: args.todas, slugs: args.slugs, diferentes });

  log(`Commit atual: ${head}`);
  log(`Última carga no D1: ${commitAnterior || '(nenhuma registrada)'}`);
  if (comparacao) log(`Comparando com: ${comparacao}`);
  log(`Origem: ${plano.origem}`);
  log(`Normas na base: ${base.size}${slugsD1 ? ` · no D1: ${slugsD1.size}` : ''}`);
  log(`A carregar: ${plano.carregar.length} · a apagar: ${plano.apagar.length}`);
  if (args.dryRun) log('MODO DRY-RUN: nada será gravado.');
  log('');

  let falhas = 0;
  const feitos = { carregadas: [], apagadas: [] };

  for (const slug of plano.apagar) {
    log(`− apagar ${slug}`);
    if (args.dryRun) continue;
    try {
      await cliente.lote(apagarNorma(slug));
      feitos.apagadas.push(slug);
    } catch (err) {
      falhas++;
      log(`  ✗ ${slug}: ${err.message}`);
    }
  }

  for (let i = 0; i < plano.carregar.length; i++) {
    const slug = plano.carregar[i];
    try {
      const leg = await lerNorma(repo, slug);
      const novo = slugsD1 && !slugsD1.has(slug) ? ' (nova no D1)' : '';
      log(`[${i + 1}/${plano.carregar.length}] ${slug} → "${leg.nome}" ` +
        `[${leg.tipoNorma || '?'} · ${leg.esfera || '?'} · ${leg.ano || '?'}` +
        `${leg.revogado ? ' · revogada' : ''}] (${leg.dispositivos.length} dispositivos)${novo}`);
      if (leg.slug !== slug) throw new Error(`campo arquivo do .md ("${leg.slug}") diferente do nome do arquivo`);
      if (args.dryRun) continue;
      for (const comandos of gravarNorma(leg)) await cliente.lote(comandos);
      feitos.carregadas.push(slug);
    } catch (err) {
      falhas++;
      log(`  ✗ ${slug}: ${err.message}`);
    }
  }

  if (plano.sobrando.length) {
    log(`\nNo D1 sem estar na base (mantidas): ${plano.sobrando.join(', ')}`);
  }

  const gravarEstado = !args.dryRun && cliente && falhas === 0 && !args.slugs;
  if (gravarEstado) {
    await cliente.consultar(
      `INSERT INTO carga_d1 (chave, valor, atualizado_em) VALUES (?, ?, datetime('now'))
       ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor, atualizado_em = excluded.atualizado_em`,
      [CHAVE_COMMIT, head]);
  }

  log(`\nConcluído: ${feitos.carregadas.length} carregadas, ${feitos.apagadas.length} apagadas, ${falhas} falhas` +
    (args.dryRun ? ' (dry-run)' : '') + (gravarEstado ? `; última carga = ${head.slice(0, 7)}` : ''));

  await resumoActions([
    `### Carga do D1${args.dryRun ? ' (dry-run)' : ''}`,
    '',
    `- Origem: ${plano.origem}`,
    `- Carregadas: ${args.dryRun ? plano.carregar.length + ' (simulado)' : feitos.carregadas.length}` +
      (plano.carregar.length ? ` — ${plano.carregar.join(', ')}` : ''),
    `- Apagadas: ${args.dryRun ? plano.apagar.length + ' (simulado)' : feitos.apagadas.length}` +
      (plano.apagar.length ? ` — ${plano.apagar.join(', ')}` : ''),
    `- Falhas: ${falhas}`
  ]);

  return { plano, falhas, head };
}

/** id do D1 no wrangler.jsonc da biblioteca (o mesmo banco que o Worker usa). */
export function idDoBanco(repo) {
  try {
    const texto = readFileSync(join(repo, 'cloudflare', 'biblioteca', 'wrangler.jsonc'), 'utf8');
    return texto.match(/"database_id"\s*:\s*"([^"]+)"/)?.[1] || null;
  } catch {
    return null;
  }
}

/** No GitHub Actions, o commit anterior ao push (github.event.before). */
function commitAntesDoPush() {
  try {
    const evento = JSON.parse(readFileSync(process.env.GITHUB_EVENT_PATH, 'utf8'));
    return evento.before || null;
  } catch {
    return null;
  }
}

// Execução direta
if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith('carregar-d1.mjs')) {
  const args = lerArgs(process.argv.slice(2));
  if (!args.base && process.env.GITHUB_EVENT_PATH) {
    const antes = commitAntesDoPush();
    if (antes && !/^0+$/.test(antes)) args.base = antes;
  }
  const { CF_API_TOKEN, CF_ACCOUNT_ID } = process.env;
  const CF_D1_DATABASE_ID = process.env.CF_D1_DATABASE_ID || idDoBanco(resolve(args.repo));
  let cliente = null;
  if (CF_API_TOKEN && CF_ACCOUNT_ID && CF_D1_DATABASE_ID) {
    cliente = clienteRest({ accountId: CF_ACCOUNT_ID, databaseId: CF_D1_DATABASE_ID, token: CF_API_TOKEN });
  } else if (!args.dryRun) {
    console.error('Erro: defina CF_API_TOKEN, CF_ACCOUNT_ID e CF_D1_DATABASE_ID (ou use --dry-run).');
    process.exit(1);
  }
  if (!existsSync(join(resolve(args.repo), 'html'))) {
    console.error('Erro: rode na raiz do repositório ou passe --repo.');
    process.exit(1);
  }
  executar(args, { cliente })
    .then(({ falhas }) => process.exit(falhas ? 1 : 0))
    .catch((err) => {
      const dica = err.status === 403 || err.status === 401
        ? '\nO token CLOUDFLARE_API_TOKEN precisa da permissão D1 (Editar).' : '';
      console.error(`Erro: ${err.message}${dica}`);
      process.exit(1);
    });
}
