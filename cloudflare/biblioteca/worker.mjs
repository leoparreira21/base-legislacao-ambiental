// Worker da biblioteca: arquivos estáticos (a biblioteca e as páginas das normas, em ASSETS)
// e a API de consulta no texto dos dispositivos (D1 "legislacao-ambiental", em DB).
// A API é a que Leo publicou em 14/11/2026 pelo painel; aqui ela passou a ser versionada e
// a responder com JSON de erro (consulta FTS mal formada derrubava o Worker com erro 1101).
// Em 27/11/2026 entraram as regras que Leo montou no chat do Cloudflare (publicadas por
// fora do repositório, o que apagou a biblioteca): consulta simples e avançada, filtros
// por tipo de norma, esfera, ano e revogados, /api/filtros e os termos para o destaque.
// Em 28/11/2026: registro das buscas sem resultado (tabela buscas_sem_resultado) e a
// página /api/lacunas, protegida pelo secret LACUNAS_TOKEN.


// ── Consulta simples: o Worker remove acentos e palavras vazias e exige todos os termos ──
// "licenciamento de dragagem" →
//   ((licenciamento OR licenciamentos) AND (dragagem OR dragagens))
//   OR "licenciamento de dragagem" OR NEAR(licenciamento dragagem, 5)
// A frase e o NEAR só existem onde os termos todos já estão: não mudam o conjunto de
// resultados, só fazem subir no rank (BM25) quem traz a expressão inteira ou os termos juntos.
// ── Consulta avançada: a expressão vai ao FTS5 como foi escrita (AND, OR, NOT, NEAR,
// "frase", prefixo*, parênteses) ─────────────────────────────────────────────────────────
const MAPA_ACENTOS = { 'á': 'a', 'à': 'a', 'ã': 'a', 'â': 'a', 'é': 'e', 'ê': 'e', 'í': 'i', 'ó': 'o', 'õ': 'o', 'ô': 'o', 'ú': 'u', 'ç': 'c' };
const OPERADORES_FTS = new Set(['and', 'or', 'not', 'near']);
const DISTANCIA_PROXIMIDADE = 5; // NEAR do bônus de proximidade

// Palavras vazias (já sem acento): saem da consulta simples, a não ser que a busca só tenha
// elas. Termos comuns da área (licenciamento, ambiental...) não entram aqui: o BM25 já
// dá a eles menos peso que aos termos raros.
const PALAVRAS_VAZIAS = new Set([
  'ao', 'aos', 'apos', 'aquela', 'aquelas', 'aquele', 'aqueles', 'aquilo', 'as', 'assim',
  'ate', 'cada', 'caso', 'com', 'como', 'conforme', 'contra', 'contudo', 'cuja', 'cujas',
  'cujo', 'cujos', 'da', 'daquela', 'daquelas', 'daquele', 'daqueles', 'daquilo', 'das', 'de',
  'dela', 'delas', 'dele', 'deles', 'demais', 'desde', 'dessa', 'dessas', 'desse', 'desses',
  'desta', 'destas', 'deste', 'destes', 'deve', 'devem', 'devera', 'deverao', 'disso', 'disto',
  'do', 'dos', 'dum', 'duma', 'ela', 'elas', 'ele', 'eles', 'em', 'embora', 'enquanto',
  'entao', 'entre', 'essa', 'essas', 'esse', 'esses', 'esta', 'estao', 'estar', 'estas',
  'este', 'estes', 'eu', 'foi', 'foram', 'haver', 'houver', 'isso', 'isto', 'ja', 'lhe',
  'lhes', 'logo', 'mais', 'mas', 'menos', 'mesma', 'mesmas', 'mesmo', 'mesmos', 'muito', 'na',
  'naquela', 'naquelas', 'naquele', 'naqueles', 'naquilo', 'nas', 'nela', 'nelas', 'nele',
  'neles', 'nem', 'nenhum', 'nenhuma', 'nessa', 'nessas', 'nesse', 'nesses', 'nesta', 'nestas',
  'neste', 'nestes', 'nisso', 'nisto', 'no', 'nos', 'num', 'numa', 'onde', 'os', 'ou', 'outra',
  'outras', 'outro', 'outros', 'para', 'pela', 'pelas', 'pelo', 'pelos', 'perante', 'pode',
  'podem', 'podera', 'poderao', 'pois', 'por', 'porem', 'porque', 'portanto', 'pra', 'quais',
  'quaisquer', 'qual', 'qualquer', 'quando', 'que', 'quem', 'referida', 'referidas',
  'referido', 'referidos', 'respectiva', 'respectivas', 'respectivo', 'respectivos', 'sao',
  'se', 'seja', 'sejam', 'sem', 'sendo', 'ser', 'sera', 'serao', 'seu', 'seus', 'si', 'sido',
  'sob', 'sobre', 'sua', 'suas', 'tais', 'tal', 'tambem', 'tem', 'ter', 'tera', 'toda',
  'todas', 'todavia', 'todo', 'todos', 'um', 'uma', 'umas', 'uns'
]);

const normalizar = (texto) => String(texto).toLowerCase()
  .replace(/[áàãâéêíóõôúç]/g, (c) => MAPA_ACENTOS[c] || c)
  .replace(/[^a-z0-9]+/g, ' ').trim();

function extrairTermos(texto) {
  const termos = [];
  for (const t of normalizar(texto).split(' ')) {
    if (!t || t.length < 2 || OPERADORES_FTS.has(t) || termos.includes(t)) continue;
    termos.push(t);
  }
  const uteis = termos.filter((t) => !PALAVRAS_VAZIAS.has(t));
  return uteis.length ? uteis : termos; // só palavras vazias: busca literal
}

// Variações de plural (o FTS5 não faz stemming). Candidato errado não casa nada.
function variantesPlural(t) {
  const n = t.length;
  const v = [];
  const add = (x) => { if (x && x.length >= 3 && x !== t && !v.includes(x)) v.push(x); };
  if (t.endsWith('s')) {
    if (n >= 5 && /(oes|aes|aos)$/.test(t)) add(t.slice(0, -3) + 'ao'); // poluicoes, paes, orgaos
    else if (n >= 4 && t.endsWith('is')) { add(t.slice(0, -2) + 'l'); add(t.slice(0, -1)); } // animais, leis
    else if (n >= 5 && t.endsWith('es')) { add(t.slice(0, -2)); add(t.slice(0, -1)); } // autores, fases
    else if (n >= 4) add(t.slice(0, -1)); // residuos
  } else {
    const u = t[n - 1];
    // "-ao" antes da vogal: senão "protecao" virava só "protecaos" e nunca "protecoes"
    if (n >= 5 && t.endsWith('ao')) { add(t.slice(0, -2) + 'oes'); add(t + 's'); add(t.slice(0, -2) + 'aes'); }
    else if ('aeiou'.includes(u)) add(t + 's');
    else if (u === 'r' || u === 'z') add(t + 'es');
    else if (u === 'l') add(t.slice(0, -1) + 'is');
    else if (u === 'm') add(t.slice(0, -1) + 'ns');
  }
  return v;
}

export function construirConsultaSimples(texto) {
  const termos = extrairTermos(texto);
  if (!termos.length) return null;
  const grupos = termos.map((t) => [t, ...variantesPlural(t)].join(' OR '));
  if (grupos.length === 1) return grupos[0];
  const todos = grupos.map((g) => `(${g})`).join(' AND ');
  // frase como foi digitada (com as palavras vazias, que estão no índice) e proximidade
  const frase = normalizar(texto).split(' ').filter(Boolean).join(' ');
  return `(${todos}) OR "${frase}" OR NEAR(${termos.join(' ')}, ${DISTANCIA_PROXIMIDADE})`;
}

// Termos para o destaque no front-end
function termosSimples(texto) {
  const termos = [];
  for (const t of extrairTermos(texto)) termos.push(t, ...variantesPlural(t));
  return [...new Set(termos)];
}

function termosAvancados(expressao) {
  const termos = [];
  const semFrases = String(expressao).replace(/"([^"]+)"/g, (_, frase) => { termos.push(frase.trim()); return ' '; });
  for (const bruto of semFrases.split(/[^\p{L}\p{N}]+/u)) {
    const t = bruto.trim();
    if (!t || t.length < 2 || OPERADORES_FTS.has(t.toLowerCase()) || /^\d+$/.test(t)) continue; // número: distância do NEAR
    termos.push(t);
  }
  return [...new Set(termos)];
}

// modo "simples" (padrão) ou "avancado"; null quando não há o que buscar
function montarConsulta(q, modo) {
  const texto = String(q ?? '').trim();
  if (modo === 'avancado') return texto ? { modo, expressao: texto, termos: termosAvancados(texto) } : null;
  const expressao = construirConsultaSimples(texto);
  return expressao ? { modo: 'simples', expressao, termos: termosSimples(texto) } : null;
}

// ── Filtros laterais (colunas preenchidas a partir do frontmatter) ──────────────────────
const marcadores = (arr) => arr.map(() => '?').join(',');

export function lerFiltros(src) {
  const lista = (v) => String(v ?? '').split(',').map((s) => s.trim()).filter(Boolean);
  const booleano = (v, padrao) => (v === undefined || v === null || v === '' ? padrao : !(v === false || v === 'false' || v === '0'));
  return {
    tipos: lista(src.tipo_norma),
    esferas: lista(src.esfera),
    anos: lista(src.ano).map((a) => parseInt(a, 10)).filter((n) => !Number.isNaN(n)),
    tipoDispositivo: String(src.tipo || '').trim(),
    // so_vigentes é o nome antigo do mesmo filtro
    ocultarRevogados: booleano(src.ocultar_revogados ?? src.so_vigentes, true),
  };
}

// Filtros de uma busca, com as normas auxiliares (só alteram ou revogam outras) fora do resultado.
// A lista vem de /sentido/config.json (montar_biblioteca.py, pasta normas/auxiliares/).
async function filtrosDaBusca(env, src) {
  const f = lerFiltros(src);
  f.excluir = (await lerConfigSentido(env)).auxiliares;
  return f;
}

// trecho do WHERE (com d = dispositivos e l = legislacoes já no FROM)
function whereFiltros(f) {
  let sql = '';
  const args = [];
  if (f.tipos.length) { sql += ` AND l.tipo_norma IN (${marcadores(f.tipos)})`; args.push(...f.tipos); }
  if (f.esferas.length) { sql += ` AND l.esfera IN (${marcadores(f.esferas)})`; args.push(...f.esferas); }
  if (f.anos.length) { sql += ` AND l.ano IN (${marcadores(f.anos)})`; args.push(...f.anos); }
  if (f.tipoDispositivo) { sql += ' AND d.tipo = ?'; args.push(f.tipoDispositivo); }
  // Norma revogada é a de situacao = 'revogada' (README); a coluna l.revogado foi preenchida
  // pela carga a partir da tag de controle #revogado, que marca dispositivos, e não serve aqui.
  if (f.ocultarRevogados) sql += " AND COALESCE(l.situacao, 'vigente') <> 'revogada' AND d.revogado = 0";
  if (f.excluir?.length) { sql += ' AND l.slug NOT IN (SELECT value FROM json_each(?))'; args.push(JSON.stringify(f.excluir)); }
  return { sql, args };
}

const CAMPOS_BUSCA = `
  l.nome        AS legislacao_nome,
  l.slug        AS legislacao_slug,
  l.ementa      AS legislacao_ementa,
  l.categoria   AS legislacao_categoria,
  l.tipo_norma  AS legislacao_tipo_norma,
  l.esfera      AS legislacao_esfera,
  l.ano         AS legislacao_ano,
  l.revogado    AS legislacao_revogado,
  d.rotulo      AS dispositivo_rotulo,
  d.tipo        AS dispositivo_tipo,
  d.texto       AS dispositivo_texto,
  d.estrutura   AS dispositivo_estrutura,
  d.id_html     AS dispositivo_id_html,
  d.revogado    AS dispositivo_revogado`;

// Rótulo completo do dispositivo. No D1, alíneas e itens de artigo vêm só com o próprio
// nome ("alínea \"j\"", "item 2"), sem o artigo e o inciso; dispositivos diferentes com o
// mesmo texto ficavam indistinguíveis na consulta. O caminho é refeito pelo id LexML
// (art19_cpt_inc6_alij → Art. 19, caput, inciso VI, alínea "j").
const ROMANOS = [[1000, 'M'], [900, 'CM'], [500, 'D'], [400, 'CD'], [100, 'C'], [90, 'XC'], [50, 'L'], [40, 'XL'], [10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I']];
const romano = (n) => ROMANOS.reduce((s, [v, r]) => { while (n >= v) { s += r; n -= v; } return s; }, '');
const ordinal = (n) => (Number(n) < 10 ? `${n}º` : String(n));

function caminhoDoId(id) {
  const partes = id.split('_');
  partes.pop(); // o último é o próprio dispositivo, já nomeado no rótulo
  const nomes = [];
  for (let i = 0; i < partes.length; i++) {
    const p = partes[i];
    let m;
    if (p === 'adct') nomes.push('ADCT');
    else if ((m = p.match(/^art(\d+)(?:-([a-z]+))?$/))) nomes.push(`Art. ${ordinal(m[1])}${m[2] ? '-' + m[2].toUpperCase() : ''}`);
    else if (p === 'cpt') nomes.push('caput');
    else if (p === 'par' && partes[i + 1] === 'unico') { nomes.push('parágrafo único'); i++; }
    else if (p === 'par1u') nomes.push('parágrafo único');
    else if ((m = p.match(/^par(\d+)$/))) nomes.push(`§ ${ordinal(m[1])}`);
    else if ((m = p.match(/^inc(\d+)(?:-[a-z]+)?$/))) nomes.push(`inciso ${romano(Number(m[1]))}`);
    else if ((m = p.match(/^ali([a-z])(?:-[a-z]+)?$/))) nomes.push(`alínea "${m[1]}"`);
    else if ((m = p.match(/^item(\d+)(?:-[a-z]+)?$/))) nomes.push(`item ${m[1]}`);
    else if ((m = p.match(/^ite([\d-]+)$/))) nomes.push(`item ${m[1].replace(/-/g, '.')}`);
    else return null; // forma desconhecida: fica o rótulo original
  }
  return nomes.join(', ');
}

export function rotuloCompleto(rotulo, id) {
  if (!rotulo || !id || !/^(alínea|item )/.test(rotulo)) return rotulo;
  const caminho = caminhoDoId(id);
  return caminho ? `${caminho}, ${rotulo}` : rotulo;
}

const comLink = (r) => ({
  ...r,
  dispositivo_rotulo: rotuloCompleto(r.dispositivo_rotulo, r.dispositivo_id_html),
  link: r.dispositivo_id_html ? `${r.legislacao_slug}.html#${r.dispositivo_id_html}` : `${r.legislacao_slug}.html`,
});

async function buscar(env, expressao, filtros, limit = 20) {
  const f = whereFiltros(filtros);
  const { results } = await env.DB.prepare(`SELECT ${CAMPOS_BUSCA}
    FROM dispositivos_fts
    JOIN dispositivos d ON d.id = dispositivos_fts.rowid
    JOIN legislacoes l ON l.id = d.legislacao_id
    WHERE dispositivos_fts MATCH ?${f.sql}
    ORDER BY rank LIMIT ?`).bind(expressao, ...f.args, limit).all();
  const resultados = results.map(comLink);
  return { total: resultados.length, resultados };
}

// ── Faixas da consulta simples (Leo, 06/12/2026) ───────────────────────────────────────
// Na lista por norma da consulta simples, a norma sobe conforme o lugar onde estão os termos:
//   faixa 1: todos os termos no título (nome ou apelido da norma), ex.: "conama", "conama 237";
//   faixa 2: todos os termos na súmula (ementa), ou parte no título e o resto na súmula,
//            ex.: "conama efluentes" acha a Resolução CONAMA 430 (título + súmula);
//   faixa 3: os termos só aparecem no texto dos dispositivos.
// O termo casa pela palavra inteira, com as mesmas variações de plural da busca no texto.
// Dentro de cada faixa a ordem continua a do BM25 (melhor dispositivo). Norma da faixa 1 ou 2
// sem nenhum dispositivo com todos os termos também entra (com 0 ocorrências), no fim da faixa.
// Para identificar a norma por número no título, 21.023 e 21023 são equivalentes.
// Não alterar a tokenização FTS5 dos dispositivos.
const semPontosMilhar = (texto) => String(texto).replace(/\b\d{1,3}(?:\.\d{3})+\b/g, (n) => n.replaceAll('.', ''));

export function faixaDaNorma(grupos, nome, ementa) {
  if (!grupos.length) return 3;
  const tituloP = new Set(normalizar(semPontosMilhar(nome ?? '')).split(' '));
  const ementaP = new Set(normalizar(semPontosMilhar(ementa ?? '')).split(' '));
  const casa = (palavras) => (g) => g.some((t) => palavras.has(t));
  if (grupos.every(casa(tituloP))) return 1;
  if (grupos.every((g) => casa(tituloP)(g) || casa(ementaP)(g))) return 2;
  return 3;
}

async function faixasDaConsulta(env, texto, filtros) {
  const grupos = extrairTermos(semPontosMilhar(texto)).map((t) => [t, ...variantesPlural(t)]);
  if (!grupos.length) return new Map();
  const f = whereFiltrosNorma(filtros);
  const { results } = await env.DB.prepare(`SELECT l.id, l.nome, l.apelido, l.ementa FROM legislacoes l WHERE 1 = 1${f.sql}`)
    .bind(...f.args).all();
  const faixas = new Map();
  for (const r of results ?? []) {
    if (r.id == null) continue;
    const faixa = faixaDaNorma(grupos, [r.nome, r.apelido].filter(Boolean).join(' '), r.ementa);
    if (faixa < 3) faixas.set(r.id, faixa);
  }
  return faixas;
}

// Busca agrupada por norma: cada norma aparece uma vez, com o número de dispositivos em
// que a busca aparece e o dispositivo mais relevante (menor rank do FTS5) para abrir.
// Com faixas (Map id → 1 | 2, consulta simples), a ordem é faixa e depois BM25.
async function buscarPorNorma(env, expressao, filtros, limit = 100, faixas = null) {
  const f = whereFiltros(filtros);
  const ids = (n) => JSON.stringify(faixas ? [...faixas].filter(([, v]) => v === n).map(([id]) => id) : []);
  const { results } = await env.DB.prepare(`
    WITH hits AS (
      SELECT d.legislacao_id, d.rotulo, d.tipo, d.texto, d.estrutura, d.id_html, d.revogado,
             dispositivos_fts.rank AS r
      FROM dispositivos_fts
      JOIN dispositivos d ON d.id = dispositivos_fts.rowid
      JOIN legislacoes l ON l.id = d.legislacao_id
      WHERE dispositivos_fts MATCH ?${f.sql}
    ), ord AS (
      SELECT *, ROW_NUMBER() OVER (PARTITION BY legislacao_id ORDER BY r) AS pos,
             COUNT(*) OVER (PARTITION BY legislacao_id) AS ocorrencias
      FROM hits
    )
    SELECT o.legislacao_id, l.nome AS legislacao_nome, l.slug AS legislacao_slug, l.ementa AS legislacao_ementa,
           l.categoria AS legislacao_categoria, l.tipo_norma AS legislacao_tipo_norma,
           l.esfera AS legislacao_esfera, l.ano AS legislacao_ano, l.revogado AS legislacao_revogado,
           o.rotulo AS dispositivo_rotulo, o.tipo AS dispositivo_tipo,
           o.texto AS dispositivo_texto, o.estrutura AS dispositivo_estrutura,
           o.id_html AS dispositivo_id_html, o.revogado AS dispositivo_revogado, o.ocorrencias
    FROM ord o
    JOIN legislacoes l ON l.id = o.legislacao_id
    WHERE o.pos = 1
    ORDER BY CASE WHEN o.legislacao_id IN (SELECT value FROM json_each(?)) THEN 1
                  WHEN o.legislacao_id IN (SELECT value FROM json_each(?)) THEN 2 ELSE 3 END, o.r
    LIMIT ?`).bind(expressao, ...f.args, ids(1), ids(2), limit).all();
  let normas = results.map(comLink);
  if (faixas?.size) normas = await completarFaixas(env, normas, faixas, filtros, limit);
  return {
    total_normas: normas.length,
    total_dispositivos: normas.reduce((s, n) => s + n.ocorrencias, 0),
    normas,
  };
}

// Marca a faixa de cada norma e acrescenta, no fim da faixa dela, a norma da faixa 1 ou 2 que
// não tem dispositivo com todos os termos. Com filtro de tipo de dispositivo, não acrescenta:
// quem filtra pelo tipo procura dispositivos.
async function completarFaixas(env, normas, faixas, filtros, limit) {
  const marcadas = normas.map((n) => ({ ...n, faixa: faixas.get(n.legislacao_id) ?? 3 }));
  if (filtros.tipoDispositivo) return marcadas;
  const presentes = new Set(marcadas.map((n) => n.legislacao_id));
  const faltam = [...faixas.keys()].filter((id) => !presentes.has(id));
  if (!faltam.length) return marcadas;
  const extras = (await normasPorId(env, faltam, filtros))
    .map((l) => comLink({
      legislacao_id: l.id, legislacao_nome: l.legislacao_nome, legislacao_slug: l.legislacao_slug,
      legislacao_ementa: l.legislacao_ementa, legislacao_tipo_norma: l.legislacao_tipo_norma,
      legislacao_esfera: l.legislacao_esfera, legislacao_ano: l.legislacao_ano,
      legislacao_revogado: l.legislacao_situacao === 'revogada' ? 1 : 0,
      dispositivo_rotulo: null, dispositivo_tipo: null, dispositivo_texto: null, dispositivo_estrutura: null,
      dispositivo_id_html: null, dispositivo_revogado: 0, ocorrencias: 0, faixa: faixas.get(l.id),
    }))
    .sort((a, b) => String(a.legislacao_nome).localeCompare(String(b.legislacao_nome), 'pt-BR', { numeric: true }));
  // ordenação estável: dentro da faixa, as com dispositivo (já em ordem de BM25) vêm antes
  return [...marcadas, ...extras].sort((a, b) => a.faixa - b.faixa).slice(0, limit);
}

// Todos os dispositivos de uma norma que casam com a busca (lista do cartão da norma).
async function buscarNaNorma(env, expressao, filtros, slug, offset = 0) {
  const f = whereFiltros(filtros);
  const { results } = await env.DB.prepare(`SELECT ${CAMPOS_BUSCA}
    FROM dispositivos_fts
    JOIN dispositivos d ON d.id = dispositivos_fts.rowid
    JOIN legislacoes l ON l.id = d.legislacao_id
    WHERE dispositivos_fts MATCH ? AND l.slug = ?${f.sql}
    ORDER BY d.ordem, d.id LIMIT 1000 OFFSET ?`).bind(expressao, slug, ...f.args, offset).all();
  return { slug, total: results.length, proximo_offset: results.length === 1000 ? offset + results.length : null, resultados: results.map(comLink) };
}

// ── Busca por sentido (Vectorize + Workers AI) ──────────────────────────────────────────
// Dois índices com o mesmo modelo:
// - legislacao-dispositivos (VECTORIZE): um vetor por dispositivo, id = dispositivos.id.
//   Texto: identificação da norma + estrutura (título, capítulo...) + rótulo + texto.
// - legislacao-normas (VECTORIZE_NORMAS): um vetor por norma, id = legislacoes.id.
//   Texto: nome + súmula (ementa). É o que diz do que a norma trata como um todo.
// O resultado é uma lista de NORMAS, ordenada pela nota da norma (semelhança da pergunta
// com nome + súmula); abaixo de cada uma, os dispositivos dela que passaram da nota.
// Os resultados são SUGESTÕES: uma norma entra se a nota dela passar de NOTA_MINIMA_NORMA
// ou se algum dispositivo dela passar de NOTA_MINIMA (similaridade de cosseno). As notas
// são fixas; se nada passar delas, a lista volta vazia (é uma lacuna) e nunca se afrouxa
// a nota para preencher a lista.
// Rodada "normal" do cron: minutos múltiplos de 10 (as outras só rodam durante a carga)
export const deveSincronizar = (horario) => new Date(horario).getUTCMinutes() % 10 === 0;

export const MODELO_EMBEDDING = '@cf/baai/bge-m3';
// Calibrada em 29/11/2026 com 10 perguntas sobre licenciamento no PR (nota exata):
// 0,65 só deixa passar sugestões pertinentes (4 das 10 perguntas tiveram sugestão);
// 0,60 já trazia ruído (terminal portuário para "posto de gasolina") e 0,55, um artigo da CLT.
// Decisão de Leo: manter 0,65 (precisão acima de volume).
export const NOTA_MINIMA = 0.65;
// Nota mínima da norma (pergunta × nome + súmula). PROVISÓRIA: igual à dos dispositivos
// até ser calibrada com as mesmas perguntas em /api/sentido-diagnostico (lista "normas").
export const NOTA_MINIMA_NORMA = 0.65;
const TOPK_SENTIDO = 50;               // dispositivos lidos do índice (máximo do Vectorize com returnValues)
const TOPK_NORMAS = 50;                // normas lidas do índice
// Busca híbrida (Leo, 05/12/2026): a busca por palavra (FTS5, todos os termos, como a consulta
// simples) entra junto com a por sentido. As duas listas se juntam pela fusão de rankings
// recíprocos (RRF): cada norma soma 1/(RRF_K + posição) em cada lista em que aparece.
const RRF_K = 60;
const TOPK_PALAVRA = 50;               // normas lidas da busca por palavra para o RRF
const ENTRAM_POR_PALAVRA = 10;         // as primeiras normas da busca por palavra entram no resultado
// Súmula (Leo, 05/12/2026): na parte da busca por palavra, a correspondência na súmula (ementa)
// vale muito mais que nos dispositivos. Norma com todos os termos digitados na súmula forma uma
// terceira lista no RRF, com peso PESO_SUMULA, e entra no resultado.
const PESO_SUMULA = 3;
const ENTRAM_POR_SUMULA = 10;
// Pesos das tags (Leo, 30/12/2026; scripts/pesos_tags.py): para cada tag que o texto digitado cita,
// a norma soma 4 (súmula ou nota verde), 3 (definição), 2 (tag) e 1 (considerando). A soma ordena o
// resultado. A norma com o assunto na súmula vale como a de âmbito citado. Só entra
// por ela a norma que ao menos define o assunto (tag comum e considerando só ordenam).
const PESO_MINIMO_TAGS = 3;
// O âmbito citado (ambitos.json) vale como tag comum para a norma sem peso. Sem isso, o corte
// tiraria normas que Leo mandou aparecer, como as de serviço de saúde em "exames complementares".
const PESO_AMBITO = 2;
// Corte (Leo, 31/12/2026): sai a norma cujo produto peso × nota de sentido (p·x) é menor que isto.
export const CORTE_PRODUTO = 0.3;
const MAX_IDS_VECTORIZE = 20; // limite do getByIds: com 21 ids o Vectorize recusa o pedido
const MAX_NORMAS_SENTIDO = 20;         // normas devolvidas
const MAX_DISPOSITIVOS_POR_NORMA = 3;  // dispositivos mostrados abaixo de cada norma
const MAX_DISPOSITIVOS_GERAIS = 10;    // dispositivos de normas gerais (uso "dispositivo")
const MAX_CARACTERES_INDEXADOS = 8000; // bge-m3 foi treinado até ~8 mil tokens; 28 dispositivos passam disso
const LOTE_EMBEDDING = 50;             // textos por chamada ao Workers AI
// O limite de 60 mil tokens do bge-m3 vale para a chamada inteira, e o modelo conta cada
// texto do lote pelo tamanho do MAIOR (completa os curtos até ele): 1 texto de 8 mil
// caracteres + 49 curtos = 50 × 1.589 = 79.450 tokens (erro 8007). Por isso o custo de um
// lote é (número de textos × maior texto) e os textos entram ordenados por tamanho, para
// os longos irem juntos e os curtos não pagarem pelo tamanho deles.
const MAX_CARACTERES_LOTE = 100000; // ~20 a 40 mil tokens

// Lotes de até LOTE_EMBEDDING textos com (textos × maior texto) <= MAX_CARACTERES_LOTE
export function montarLotes(itens, tamanho = (x) => x.length) {
  const ordenados = [...itens].sort((a, b) => tamanho(a) - tamanho(b));
  const lotes = [];
  let atual = [], maior = 0;
  for (const item of ordenados) {
    const n = tamanho(item);
    const novoMaior = Math.max(maior, n);
    if (atual.length && (atual.length >= LOTE_EMBEDDING || (atual.length + 1) * novoMaior > MAX_CARACTERES_LOTE)) {
      lotes.push(atual); atual = []; maior = 0;
    }
    atual.push(item);
    maior = Math.max(maior, n);
  }
  if (atual.length) lotes.push(atual);
  return lotes;
}
const MAX_POR_RODADA = 2000;           // dispositivos por rodada do cron (a cada 2 min na carga, 10 min depois)

// Tabela de controle: o que já foi indexado, com a assinatura do conteúdo na época.
// O cron reindexa só onde a assinatura mudou (texto, rótulo, estrutura, norma ou situação).
const SQL_TABELA_VETORES = `CREATE TABLE IF NOT EXISTS vetores (
  dispositivo_id INTEGER PRIMARY KEY,
  assinatura     TEXT NOT NULL,
  atualizado_em  TEXT NOT NULL DEFAULT (datetime('now'))
)`;
const SQL_ASSINATURA = `l.slug || char(31) || l.nome || char(31) || COALESCE(d.estrutura, '') || char(31)
  || COALESCE(d.rotulo, '') || char(31) || COALESCE(d.id_html, '') || char(31) || d.texto || char(31)
  || d.revogado || char(31) || COALESCE(l.situacao, 'vigente')`;
// O mesmo controle para o vetor de cada norma
const SQL_TABELA_VETORES_NORMAS = `CREATE TABLE IF NOT EXISTS vetores_normas (
  legislacao_id  INTEGER PRIMARY KEY,
  assinatura     TEXT NOT NULL,
  atualizado_em  TEXT NOT NULL DEFAULT (datetime('now'))
)`;

// Índices das tabelas de controle. As colunas já são a chave primária: o índice só serve de
// cobertura para as varreduras (contagens e busca de órfãos), que leem menos páginas que na tabela.
const SQL_INDICE_VETORES = 'CREATE INDEX IF NOT EXISTS idx_vetores_dispositivo_id ON vetores(dispositivo_id)';
const SQL_INDICE_VETORES_NORMAS = 'CREATE INDEX IF NOT EXISTS idx_vetores_normas_legislacao_id ON vetores_normas(legislacao_id)';

async function criarTabelaVetores(env) {
  await env.DB.prepare(SQL_TABELA_VETORES).run();
  await env.DB.prepare(SQL_INDICE_VETORES).run();
}
async function criarTabelaVetoresNormas(env) {
  await env.DB.prepare(SQL_TABELA_VETORES_NORMAS).run();
  await env.DB.prepare(SQL_INDICE_VETORES_NORMAS).run();
}

// Revogado para o filtro do Vectorize: o dispositivo ou a norma inteira (mesma regra de whereFiltros)
const revogadoNoVetor = (r) => (r.revogado || r.situacao === 'revogada' ? 1 : 0);

export function textoIndexado(r) {
  const partes = [r.nome, r.estrutura, rotuloCompleto(r.rotulo, r.id_html), r.texto]
    .map((p) => String(p ?? '').trim()).filter(Boolean);
  return partes.join('\n').slice(0, MAX_CARACTERES_INDEXADOS);
}

// Texto do vetor da norma: nome + súmula + âmbito (normas setoriais)
export function textoNorma(r, ambito = []) {
  const partes = [r.nome, r.ementa, ambito.length ? `Âmbito: ${ambito.join('; ')}` : '']
    .map((p) => String(p ?? '').trim()).filter(Boolean);
  return partes.join('\n').slice(0, MAX_CARACTERES_INDEXADOS);
}
const assinaturaNorma = (r, ambito) => [r.slug, r.nome, r.ementa ?? '', r.situacao ?? 'vigente', ambito.join('|')].join('\x1f');

// ── Uso e âmbito das normas (consultas/uso-normas.csv + ambitos.json + sinonimos.json) ──
// montar_biblioteca.py publica tudo em /sentido/config.json; o Worker lê pelos ASSETS.
// uso "norma": o resultado é a norma inteira (normas de tema definido, como as INs do IAT);
// uso "dispositivo": o resultado é o dispositivo (políticas, normas gerais); "ambos" ou
// norma fora da planilha: como "norma". Âmbito citado na pergunta segue a regra da busca
// do site (motor.js): todas as palavras da expressão, pelo radical, com os sinônimos.
// as mesmas palavras vazias do motor.js (a lista de cima é a da consulta simples)
const VAZIAS_AMBITO = new Set('a o e as os de da do das dos em no na nos nas um uma uns umas por para pelo pela pelos pelas com sem que se ou ao aos à às sua seu suas seus como mais menos ser sao esta este isso essa esse entre sobre ate apos tipo outro outra outros outras qual quais'.split(' '));
const palavrasNormalizadas = (t) => String(t ?? '').normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase().match(/[a-z0-9]+/g) || [];
export function radical(w) {
  if (/^\d/.test(w) || w.length <= 3) return w;
  if (w.endsWith('oes') || w.endsWith('aes')) w = w.slice(0, -3) + 'ao';
  else if (w.endsWith('ais')) w = w.slice(0, -3) + 'al';
  else if (w.endsWith('eis')) w = w.slice(0, -3) + 'el';
  else if (w.endsWith('ns')) w = w.slice(0, -2) + 'm';
  else if (w.endsWith('res') || w.endsWith('zes')) w = w.slice(0, -2);
  else if (w.endsWith('s') && !w.endsWith('ss')) w = w.slice(0, -1);
  if (w.length > 4 && /[aoe]$/.test(w)) w = w.slice(0, -1);
  return w;
}
// Letra isolada depois de "grupo", "classe" etc. faz parte do rótulo ("grupo a", "grupo e"): não é
// palavra vazia. Sem isso, "grupo e" virava só "grupo" e "grupo de trabalho" casava com ele.
const QUALIFICAM_LETRA = new Set(['grupo', 'grupos', 'subgrupo', 'classe', 'classes', 'categoria', 'anexo']);
// Siglas que o radical reduziria a outra sigla ("pgrs" → "pgr", "cras" → "cra"): ficam como estão.
const SIGLAS = new Set(['pgrs', 'pgrss', 'cras']);
const radicais = (t) => {
  const ws = palavrasNormalizadas(t);
  const out = [];
  ws.forEach((w, i) => {
    if (/^[a-e]$/.test(w) && QUALIFICAM_LETRA.has(ws[i - 1])) { out.push(w); return; }
    if (VAZIAS_AMBITO.has(w)) return;
    out.push(SIGLAS.has(w) ? w : radical(w));
  });
  return out;
};

export function prepararConfig(bruta = {}) {
  const normas = bruta.normas ?? {};
  const setores = {};
  for (const [slug, n] of Object.entries(normas)) {
    if (n.uso !== 'dispositivo' && n.ambito?.length) setores[slug] = n.ambito.map((rot) => ({ rot, t: radicais(rot) })).filter((p) => p.t.length);
  }
  const frase = (t) => ({ rot: t, t: radicais(t) });
  // Equivalências (sinonimos.json): cada chave e as suas alternativas formam um grupo; vale nos dois sentidos.
  const equivalencias = Object.entries(bruta.sinonimos ?? {}).filter(([k]) => !k.startsWith('_'))
    .map(([chave, alts]) => [chave, ...alts].map(frase).filter((f) => f.t.length));
  // Hierarquia, relacionados e exceções (hierarquia.json)
  const h = bruta.hierarquia ?? {};
  const gerais = Object.fromEntries(Object.entries(h.termos_gerais ?? {}).filter(([k]) => !k.startsWith('_')));
  const relacionados = Object.fromEntries(Object.entries(h.relacionados ?? {}).filter(([k]) => !k.startsWith('_')));
  const excecoes = Object.fromEntries(Object.entries(h.excecoes_sobe ?? {}).filter(([k]) => !k.startsWith('_')));
  const descendentes = (g, vistos = new Set()) => (gerais[g] ?? []).flatMap((f) => (vistos.has(f) ? [] : (vistos.add(f), [f, ...descendentes(f, vistos)])));
  const pais = {};
  for (const [g, filhos] of Object.entries(gerais)) for (const f of filhos) (pais[f] ??= []).push(g);
  // compatibilidade: a lista antiga de sinônimos (chave → alternativas)
  const sinonimos = equivalencias.flatMap((grupo) => grupo.map((f) => ({ chave: f.t, alts: grupo.filter((o) => o !== f).flatMap((o) => o.t) })));
  return {
    usoDe: (slug) => normas[slug]?.uso ?? 'ambos',
    ambitoDe: (slug) => normas[slug]?.ambito ?? [],
    grupoDe: (slug) => normas[slug]?.grupo ?? 'outra',
    setores, sinonimos, equivalencias,
    gerais: Object.keys(gerais).map((g) => ({ termo: g, t: radicais(g), filhos: descendentes(g).map(frase) })),
    pais, irmaos: (f) => (pais[f] ?? []).flatMap((g) => gerais[g]).filter((x) => x !== f),
    relacionados, excecoes: Object.entries(excecoes).map(([k, v]) => ({ t: radicais(k), gerais: v.map(frase) })),
    termosConhecidos: [...new Set([...Object.keys(gerais), ...Object.values(gerais).flat(), ...Object.keys(relacionados)])].map(frase),
    vocabulario: (bruta.vocabulario ?? []).filter((t) => typeof t === 'string' && t.trim()),
    // normas auxiliares (só alteram ou revogam outras): fora do resultado de todas as buscas
    auxiliares: (bruta.auxiliares ?? []).filter((t) => typeof t === 'string'),
    vocabT: (bruta.vocabulario ?? []).filter((t) => typeof t === 'string' && t.trim()).map(frase).filter((f) => f.t.length),
    filhos: (g) => gerais[g] ?? [],
    tags: Object.entries(bruta.tags ?? {}).map(([tag, v]) => ({ tag, frases: v.formas.map(frase).filter((f) => f.t.length), pesos: v.pesos, sumula: new Set(v.sumula ?? []), ampla: !!v.ampla })),
  };
}

// Lê a pergunta pelas relações entre termos (decisões de Leo, 05/12 e 10/12/2026). Equivalências e
// termos do vocabulário valem pela expressão inteira e contígua na pergunta ("defensivo agricola"
// não solta "agricola"; "parcelamento ... solo" espalhados não formam "parcelamento do solo"):
// - digitadas: palavras da pergunta, na ordem (as posições contam);
// - frasesEq: expressões equivalentes às que a pergunta traz;
// - frasesSobe: termos gerais alcançados por exceção (excecoes_sobe): entram no âmbito, mas NÃO
//   descem para os específicos do termo geral (só desce o termo geral digitado ou equivalente);
// - frasesDesc: termos específicos (e equivalentes deles) dos termos gerais digitados;
// - sugestoes: termo geral, irmãos e relacionados dos termos citados, fora do resultado.
// Cada frase guarda as palavras digitadas que a trouxeram (de) e a posição delas na pergunta (pos).
const contido = (t, conj) => t.length > 0 && t.every((w) => conj.has(w));
// Menor trecho da pergunta que contém todas as palavras de t: { ini, fim } ou null
function janela(t, lista) {
  const alvo = [...new Set(t)];
  if (!alvo.length) return null;
  let melhor = null;
  for (let i = 0; i < lista.length; i++) {
    if (!alvo.includes(lista[i])) continue;
    const faltam = new Set(alvo);
    for (let j = i; j < lista.length; j++) {
      faltam.delete(lista[j]);
      if (!faltam.size) { if (!melhor || j - i < melhor.fim - melhor.ini) melhor = { ini: i, fim: j }; break; }
    }
  }
  return melhor;
}
const MAX_LACUNAS_AMBITO = 2; // palavras de outro assunto entre as da expressão de âmbito ("loteamento em área de manancial")
// A expressão casa se cada palavra dela for digitada ou fizer parte de uma frase inteira contida nela,
// com no máximo `maxLacunas` palavras alheias entre elas. Devolve { usadas, lacunas, posicoes } ou null.
function casa(exprT, lista, frases, maxLacunas = 0) {
  const conj = new Set(exprT);
  const usadas = frases.filter((f) => contido(f.t, conj));
  const daFrase = new Set(usadas.flatMap((f) => f.t));
  const resto = [...new Set(exprT.filter((w) => !daFrase.has(w)))];
  const jr = resto.length ? janela(resto, lista) : null;
  if (resto.length && !jr) return null;
  const blocos = [...(jr ? [jr] : []), ...usadas.map((f) => f.pos).filter(Boolean)];
  if (!blocos.length) return { usadas, lacunas: 0, posicoes: [] };
  const posicoes = new Set();
  if (jr) for (let k = jr.ini; k <= jr.fim; k++) if (resto.includes(lista[k])) posicoes.add(k);
  for (const f of usadas) if (f.pos) for (let k = f.pos.ini; k <= f.pos.fim; k++) posicoes.add(k);
  const ini = Math.min(...blocos.map((b) => b.ini));
  const fim = Math.max(...blocos.map((b) => b.fim));
  const lacunas = Math.max(0, fim - ini + 1 - posicoes.size);
  return lacunas <= maxLacunas ? { usadas, lacunas, posicoes: [...posicoes] } : null;
}
export function analisarPergunta(q, cfg) {
  const lista = radicais(q);
  const frasesEq = [];
  for (const grupo of cfg.equivalencias ?? []) {
    let achada = null, pos = null;
    for (const f of grupo) { const r = casa(f.t, lista, []); if (r) { achada = f; pos = { ini: Math.min(...r.posicoes), fim: Math.max(...r.posicoes) }; break; } }
    if (achada) grupo.filter((f) => f !== achada).forEach((f) => frasesEq.push({ t: f.t, de: achada.t, pos }));
  }
  const onde = (t) => { const r = casa(t, lista, frasesEq); return r ? { r, pos: r.posicoes.length ? { ini: Math.min(...r.posicoes), fim: Math.max(...r.posicoes) } : null } : null; };
  const citado = (t) => onde(t) !== null;
  const frasesSobe = [];
  for (const e of cfg.excecoes ?? []) { const o = onde(e.t); if (o) e.gerais.forEach((g) => frasesSobe.push({ t: g.t, de: e.t, pos: o.pos, sobe: true })); }
  const frasesDesc = [];
  for (const g of cfg.gerais ?? []) {
    const o = onde(g.t);
    if (!o) continue;
    for (const f of g.filhos) {
      frasesDesc.push({ t: f.t, de: g.t, pos: o.pos });
      for (const grupo of cfg.equivalencias ?? []) if (grupo.some((x) => x.rot === f.rot)) grupo.forEach((x) => frasesDesc.push({ t: x.t, de: g.t, pos: o.pos }));
    }
  }
  const sugestoes = new Set();
  for (const f of cfg.termosConhecidos ?? []) {
    if (!citado(f.t)) continue;
    for (const g of cfg.pais?.[f.rot] ?? []) sugestoes.add(g);
    for (const i of cfg.irmaos?.(f.rot) ?? []) sugestoes.add(i);
    for (const r of cfg.relacionados?.[f.rot] ?? []) sugestoes.add(r);
  }
  return { digitadas: lista, frasesEq, frasesSobe, frasesDesc, citado, sugestoes: [...sugestoes].filter((t) => !citado(radicais(t))) };
}

// Tags que o texto digitado cita, pelas palavras da tag ou por expressão equivalente (formas-tags.json
// e sinonimos.json), com até uma palavra alheia no meio ("águas superficiais e subterrâneas").
// A tag específica vence a geral contida nela: "posto de combustível" não cita "combustivel" (regra 1).
const MAX_LACUNAS_TAG = 1;
function citacoesDeTags(q, cfg) {
  if (!cfg.tags?.length) return [];
  const { digitadas, frasesEq } = analisarPergunta(q, cfg);
  const achadas = [];
  for (const t of cfg.tags) {
    const pos = new Set();
    let expr = null;
    for (const f of t.frases) {
      const r = casa(f.t, digitadas, frasesEq, MAX_LACUNAS_TAG);
      if (r && r.posicoes.length > pos.size) { pos.clear(); r.posicoes.forEach((k) => pos.add(k)); expr = f.rot; }
    }
    if (expr) achadas.push({ ...t, pos, expr });
  }
  return achadas.filter((a) => !achadas.some((b) => b.pos.size > a.pos.size && [...a.pos].every((k) => b.pos.has(k))));
}
export const tagsCitadas = (q, cfg) => citacoesDeTags(q, cfg).map((t) => t.tag);

// slug → { soma, tags: { tag: peso }, expressoes (das tags que a norma traz na súmula) } das tags citadas.
// Tags amplas ("industria", "regularizacao") só contam se nenhuma específica foi citada, e então só
// ordenam (ampla: true): não põem norma no resultado.
export function pesosDaPergunta(q, cfg) {
  const citadas = citacoesDeTags(q, cfg);
  const especificas = citadas.filter((t) => !t.ampla);
  const ampla = !especificas.length;
  const pesos = new Map();
  for (const t of ampla ? citadas : especificas) {
    for (const [slug, peso] of Object.entries(t.pesos)) {
      const p = pesos.get(slug) ?? { soma: 0, tags: {}, ...(ampla ? { ampla } : {}) };
      p.soma += peso;
      p.tags[t.tag] = peso;
      if (!ampla && t.sumula.has(slug)) (p.expressoes ??= []).push(t.expr);
      pesos.set(slug, p);
    }
  }
  return pesos;
}

// Nota unificada (fórmula de Leo, 31/12/2026): x é a nota de sentido da norma, de 0 a 1, e p a soma dos
// pesos das tags. Vai de 0 (sem peso ou sem semelhança) até perto de 1.
export const notaUnificada = (x, p) => 2 / (1 + Math.exp(-(p ?? 0) * (x ?? 0) / 2)) - 1;

// Palavras digitadas que a expressão explica: as próprias e as que trouxeram as frases usadas.
function explicadas(exprT, a, frases) {
  const r = casa(exprT, a.digitadas, frases, MAX_LACUNAS_AMBITO);
  const usadas = r?.usadas ?? [];
  return new Set([...exprT.filter((w) => a.digitadas.includes(w)), ...usadas.flatMap((f) => f.de)]);
}

// Especificação antes da busca por sentido (Leo, 10/12/2026): se o que foi digitado casa com termos
// do vocabulário, a biblioteca mostra "Especifique:" com esses termos antes de buscar.
// - relação direta: termos que contêm todas as palavras digitadas (o termo igual ao digitado vem
//   primeiro; depois os mais curtos);
// - relação semântica: equivalentes, termos específicos, termo geral, irmãos e relacionados do termo
//   igual ao digitado.
// Lista vazia quando nada casa ou quando o único termo é o próprio digitado.
const MAX_ESPECIFICAR = 15;
export function termosParaEspecificar(q, cfg, maximo = MAX_ESPECIFICAR) {
  const lista = radicais(q);
  if (!lista.length) return [];
  const pedidas = new Set(lista);
  const chave = (t) => radicais(t).join(' ');
  const igual = (t) => t.length === pedidas.size && t.every((w) => pedidas.has(w));
  const exatos = [], diretos = [];
  for (const v of cfg.vocabT ?? []) {
    if (!lista.every((w) => v.t.includes(w))) continue;
    (igual(v.t) ? exatos : diretos).push(v.rot);
  }
  diretos.sort((a, b) => a.length - b.length || a.localeCompare(b));
  const base = new Set(exatos.map(chave));
  for (const grupo of cfg.equivalencias ?? []) if (grupo.some((f) => igual(f.t))) grupo.forEach((f) => base.add(f.t.join(' ')));
  const semanticos = [];
  const nomes = new Set([...Object.keys(cfg.pais ?? {}), ...(cfg.gerais ?? []).map((g) => g.termo), ...Object.keys(cfg.relacionados ?? {})]);
  for (const nome of nomes) {
    if (!base.has(chave(nome))) continue;
    for (const grupo of cfg.equivalencias ?? []) if (grupo.some((f) => f.rot === nome)) grupo.forEach((f) => semanticos.push(f.rot));
    semanticos.push(...(cfg.filhos?.(nome) ?? []), ...(cfg.pais?.[nome] ?? []), ...(cfg.irmaos?.(nome) ?? []), ...(cfg.relacionados?.[nome] ?? []));
  }
  for (const grupo of cfg.equivalencias ?? []) if (grupo.some((f) => igual(f.t))) grupo.forEach((f) => semanticos.push(f.rot));
  // mesma expressão em grafias diferentes ("parcelamento solo", "parcelamento do solo"): fica a mais longa
  const porChave = new Map();
  for (const t of [...exatos, ...diretos, ...semanticos]) {
    const k = chave(t);
    if (!k) continue;
    const atual = porChave.get(k);
    if (!atual || t.length > atual.length) porChave.set(k, t);
  }
  const grafia = new Map(); // a forma mais longa de cada termo no vocabulário
  for (const v of cfg.vocabT ?? []) { const k = v.t.join(' '); if (!grafia.has(k) || v.rot.length > grafia.get(k).length) grafia.set(k, v.rot); }
  const opcoes = [...porChave.entries()].map(([k, t]) => ((grafia.get(k)?.length ?? 0) > t.length ? grafia.get(k) : t));
  if (opcoes.length <= 1 && (!opcoes.length || igual(radicais(opcoes[0])))) return [];
  return opcoes.slice(0, maximo);
}

// slug → expressões do âmbito que a pergunta cita (diretamente ou por equivalência)
export function ambitosCitados(q, cfg) {
  return citacoesDaPergunta(q, cfg).diretos;
}

// Âmbito citado em dois níveis: diretos (termo digitado, equivalente ou exceção que sobe) e por
// descida (termo específico de um termo geral digitado), mais as sugestões de pesquisa.
// Expressão de âmbito com palavras espalhadas (lacunas) só vale se as palavras dela não estiverem
// presas a outra expressão de âmbito contígua: em "parcelamento de multa por contaminação do solo",
// "solo" pertence a "contaminação do solo" e não forma "parcelamento do solo".
export function citacoesDaPergunta(q, cfg) {
  const a = analisarPergunta(q, cfg);
  const lista = a.digitadas;
  const diretasFrases = [...a.frasesEq, ...a.frasesSobe];
  const todas = [...diretasFrases, ...a.frasesDesc];
  const presas = new Map(); // posição → expressões contíguas de duas ou mais palavras que a ocupam
  for (const frases of Object.values(cfg.setores)) {
    for (const p of frases) {
      if (p.t.length < 2) continue;
      const r = casa(p.t, lista, todas, 0);
      if (r) r.posicoes.forEach((k) => (presas.get(k) ?? presas.set(k, new Set()).get(k)).add(p.rot));
    }
  }
  const vale = (p, frases) => {
    const r = casa(p.t, lista, frases, MAX_LACUNAS_AMBITO);
    if (!r) return null;
    if (r.lacunas && r.posicoes.some((k) => [...(presas.get(k) ?? [])].some((rot) => rot !== p.rot))) return null;
    return r;
  };
  const diretos = new Map();
  const descida = new Map();
  for (const [slug, frases] of Object.entries(cfg.setores)) {
    const achadas = frases.filter((p) => vale(p, diretasFrases)).map((p) => p.rot);
    if (achadas.length) { diretos.set(slug, achadas); continue; }
    const porDescida = frases.filter((p) => (vale(p, todas)?.usadas ?? []).some((f) => a.frasesDesc.includes(f))).map((p) => p.rot);
    if (porDescida.length) descida.set(slug, porDescida);
  }
  return { diretos, descida, sugestoes: a.sugestoes, analise: a };
}

// Cobertura de um conjunto de expressões citadas: quantas palavras digitadas elas explicam
export function coberturaDaPergunta(exprs, a) {
  const todas = [...a.frasesEq, ...(a.frasesSobe ?? []), ...a.frasesDesc];
  const s = new Set();
  for (const e of exprs) explicadas(radicais(e), a, todas).forEach((w) => s.add(w));
  return s.size;
}

// Lida uma vez por isolate (renovada a cada 10 min); sem o arquivo, todas as normas viram "ambos"
const CONFIG_CACHE = new WeakMap();
export async function lerConfigSentido(env) {
  const chave = env.ASSETS ?? env;
  const c = CONFIG_CACHE.get(chave);
  if (c && Date.now() - c.em < 600000) return c.cfg;
  let cfg = prepararConfig();
  try {
    const r = await env.ASSETS?.fetch(new Request('https://biblioteca.local/sentido/config.json'));
    if (r?.ok) cfg = prepararConfig(await r.json());
  } catch { /* fica a configuração vazia */ }
  CONFIG_CACHE.set(chave, { cfg, em: Date.now() });
  return cfg;
}

// Similaridade de cosseno (a mesma métrica dos índices), para normas que só vieram por um dispositivo
export function cosseno(a, b) {
  let ab = 0, aa = 0, bb = 0;
  for (let i = 0; i < a.length; i++) { ab += a[i] * b[i]; aa += a[i] * a[i]; bb += b[i] * b[i]; }
  return aa && bb ? ab / Math.sqrt(aa * bb) : 0;
}

async function gerarVetores(env, textos) {
  const r = await env.AI.run(MODELO_EMBEDDING, { text: textos });
  if (!Array.isArray(r?.data) || r.data.length !== textos.length) throw new Error('Resposta inesperada do Workers AI.');
  return r.data;
}

// O Vectorize aceita no máximo 100 ids por deleteByIds (erro 40007 acima disso).
const MAX_IDS_APAGAR = 100;
async function apagarVetores(indice, ids) {
  for (let i = 0; i < ids.length; i += MAX_IDS_APAGAR) await indice.deleteByIds(ids.slice(i, i + MAX_IDS_APAGAR).map(String));
}

// Rodada do cron: apaga os vetores de dispositivos que sumiram do D1 e (re)indexa até
// MAX_POR_RODADA dispositivos novos ou alterados. Sem pendências, só lê e sai.
export async function sincronizarVetores(env, maximo = MAX_POR_RODADA) {
  await criarTabelaVetores(env);

  const { results: orfaos } = await env.DB.prepare(`SELECT v.dispositivo_id AS id FROM vetores v
    LEFT JOIN dispositivos d ON d.id = v.dispositivo_id WHERE d.id IS NULL LIMIT 1000`).all();
  if (orfaos.length) {
    const ids = orfaos.map((o) => o.id);
    await apagarVetores(env.VECTORIZE, ids);
    await env.DB.prepare('DELETE FROM vetores WHERE dispositivo_id IN (SELECT value FROM json_each(?))')
      .bind(JSON.stringify(ids)).run();
  }

  const { results: pendentes } = await env.DB.prepare(`SELECT d.id, l.slug, l.nome, l.situacao,
      d.estrutura, d.rotulo, d.id_html, d.texto, d.revogado, ${SQL_ASSINATURA} AS assinatura
    FROM dispositivos d
    JOIN legislacoes l ON l.id = d.legislacao_id
    LEFT JOIN vetores v ON v.dispositivo_id = d.id
    WHERE v.dispositivo_id IS NULL OR v.assinatura <> ${SQL_ASSINATURA}
    ORDER BY d.id LIMIT ?`).bind(maximo).all();

  const comTexto = pendentes.map((r) => ({ r, texto: textoIndexado(r) }));
  for (const grupo of montarLotes(comTexto, (x) => x.texto.length)) {
    const lote = grupo.map((x) => x.r);
    const valores = await gerarVetores(env, grupo.map((x) => x.texto));
    await env.VECTORIZE.upsert(lote.map((r, k) => ({
      id: String(r.id),
      values: valores[k],
      metadata: { norma: r.slug, revogado: revogadoNoVetor(r) },
    })));
    await env.DB.batch(lote.map((r) => env.DB.prepare(`INSERT INTO vetores (dispositivo_id, assinatura, atualizado_em)
      VALUES (?, ?, datetime('now'))
      ON CONFLICT (dispositivo_id) DO UPDATE SET assinatura = excluded.assinatura, atualizado_em = excluded.atualizado_em`)
      .bind(r.id, r.assinatura)));
  }
  const normas = await sincronizarNormas(env);
  return { removidos: orfaos.length, indexados: pendentes.length, ...normas };
}

// Mesma rotina para o índice de normas (poucas centenas: cabem numa rodada).
async function sincronizarNormas(env) {
  await criarTabelaVetoresNormas(env);
  const { results: orfas } = await env.DB.prepare(`SELECT v.legislacao_id AS id FROM vetores_normas v
    LEFT JOIN legislacoes l ON l.id = v.legislacao_id WHERE l.id IS NULL LIMIT 1000`).all();
  if (orfas.length) {
    const ids = orfas.map((o) => o.id);
    await apagarVetores(env.VECTORIZE_NORMAS, ids);
    await env.DB.prepare('DELETE FROM vetores_normas WHERE legislacao_id IN (SELECT value FROM json_each(?))')
      .bind(JSON.stringify(ids)).run();
  }
  // A assinatura inclui o âmbito, que vem da configuração (fora do D1): compara aqui.
  const cfg = await lerConfigSentido(env);
  const { results: todas } = await env.DB.prepare(`SELECT l.id, l.slug, l.nome, l.ementa, l.situacao, v.assinatura AS atual
    FROM legislacoes l
    LEFT JOIN vetores_normas v ON v.legislacao_id = l.id
    ORDER BY l.id`).all();
  const pendentes = [];
  for (const r of todas) {
    const ambito = cfg.ambitoDe(r.slug);
    const assinatura = assinaturaNorma(r, ambito);
    if (r.atual !== assinatura && pendentes.length < MAX_POR_RODADA) pendentes.push({ ...r, ambito, assinatura });
  }
  const comTexto = pendentes.map((r) => ({ r, texto: textoNorma(r, r.ambito) }));
  for (const grupo of montarLotes(comTexto, (x) => x.texto.length)) {
    const lote = grupo.map((x) => x.r);
    const valores = await gerarVetores(env, grupo.map((x) => x.texto));
    await env.VECTORIZE_NORMAS.upsert(lote.map((r, k) => ({
      id: String(r.id),
      values: valores[k],
      metadata: { norma: r.slug, revogado: r.situacao === 'revogada' ? 1 : 0 },
    })));
    await env.DB.batch(lote.map((r) => env.DB.prepare(`INSERT INTO vetores_normas (legislacao_id, assinatura, atualizado_em)
      VALUES (?, ?, datetime('now'))
      ON CONFLICT (legislacao_id) DO UPDATE SET assinatura = excluded.assinatura, atualizado_em = excluded.atualizado_em`)
      .bind(r.id, r.assinatura)));
  }
  return { normas_removidas: orfas.length, normas_indexadas: pendentes.length };
}

// Carga completa: um vetor por dispositivo e por norma, e nenhum de id que já saiu do D1.
// Só comparar contagens não basta: a recarga do D1 troca os ids, e os vetores antigos, até
// serem apagados, fazem a conta fechar. Contagens iguais e sem órfãos = mesmos ids.
// A procura por órfãos lê as tabelas inteiras, então só roda quando as contagens já batem.
export async function cargaCompleta(env) {
  await criarTabelaVetores(env);
  await criarTabelaVetoresNormas(env);
  const r = await env.DB.prepare(`SELECT CASE
    WHEN (SELECT COUNT(*) FROM vetores) <> (SELECT COUNT(*) FROM dispositivos)
      OR (SELECT COUNT(*) FROM vetores_normas) <> (SELECT COUNT(*) FROM legislacoes) THEN 0
    WHEN EXISTS (SELECT 1 FROM vetores v LEFT JOIN dispositivos d ON d.id = v.dispositivo_id WHERE d.id IS NULL)
      OR EXISTS (SELECT 1 FROM vetores_normas v LEFT JOIN legislacoes l ON l.id = v.legislacao_id WHERE l.id IS NULL) THEN 0
    ELSE 1 END AS completa`).first();
  return !!r?.completa;
}

const vetorDaPergunta = async (env, q) => (await gerarVetores(env, [String(q).trim().slice(0, MAX_CARACTERES_INDEXADOS)]))[0];

// Notas do Vectorize para a pergunta, sem corte (o corte fica com quem chama).
// returnValues: true liga a nota exata. Sem ele o Vectorize devolve nota aproximada,
// 0,06 a 0,10 abaixo da real nas perguntas de calibração: com nota mínima fixa, só a exata serve.
async function notasPorSentido(env, vetor, filtros, topK = TOPK_SENTIDO) {
  const opcoes = { topK, returnValues: true, returnMetadata: 'none' };
  if (filtros.ocultarRevogados) opcoes.filter = { revogado: 0 };
  const { matches = [] } = await env.VECTORIZE.query(vetor, opcoes);
  return matches.map((m) => ({ id: Number(m.id), nota: m.score }));
}

// Normas: sem filtro no Vectorize (o índice não tem índice de metadados); os filtros
// ficam com o D1, e o topK cobre boa parte das normas da base.
async function notasDeNormas(env, vetor, topK = TOPK_NORMAS) {
  const { matches = [] } = await env.VECTORIZE_NORMAS.query(vetor, { topK, returnValues: true, returnMetadata: 'none' });
  return matches.map((m) => ({ id: Number(m.id), nota: m.score }));
}

const arredondar = (n) => Math.round(n * 1000) / 1000;

// Lê no D1 os dispositivos das notas, com os mesmos campos, filtros e link das outras consultas.
async function dispositivosPorId(env, notas, filtros) {
  if (!notas.length) return [];
  const f = whereFiltros(filtros);
  const { results } = await env.DB.prepare(`SELECT d.id AS dispositivo_id, d.legislacao_id, ${CAMPOS_BUSCA}
    FROM dispositivos d
    JOIN legislacoes l ON l.id = d.legislacao_id
    WHERE d.id IN (SELECT value FROM json_each(?))${f.sql}`).bind(JSON.stringify(notas.map((n) => n.id)), ...f.args).all();
  const porId = new Map(results.map((r) => [r.dispositivo_id, r]));
  return notas.filter((n) => porId.has(n.id)).map((n) => ({ ...comLink(porId.get(n.id)), nota: arredondar(n.nota) }));
}

// Filtros da norma (os de whereFiltros, menos o tipo de dispositivo)
function whereFiltrosNorma(f) {
  let sql = '';
  const args = [];
  if (f.tipos.length) { sql += ` AND l.tipo_norma IN (${marcadores(f.tipos)})`; args.push(...f.tipos); }
  if (f.esferas.length) { sql += ` AND l.esfera IN (${marcadores(f.esferas)})`; args.push(...f.esferas); }
  if (f.anos.length) { sql += ` AND l.ano IN (${marcadores(f.anos)})`; args.push(...f.anos); }
  if (f.ocultarRevogados) sql += " AND COALESCE(l.situacao, 'vigente') <> 'revogada'";
  if (f.excluir?.length) { sql += ' AND l.slug NOT IN (SELECT value FROM json_each(?))'; args.push(JSON.stringify(f.excluir)); }
  return { sql, args };
}

// Normas pelo id (vindas dos índices) ou pelo slug (âmbito citado na pergunta)
async function normasPorId(env, ids, filtros, slugs = []) {
  if (!ids.length && !slugs.length) return [];
  const f = whereFiltrosNorma(filtros);
  const { results } = await env.DB.prepare(`SELECT l.id, l.nome AS legislacao_nome, l.slug AS legislacao_slug,
      l.ementa AS legislacao_ementa, l.tipo_norma AS legislacao_tipo_norma, l.esfera AS legislacao_esfera,
      l.ano AS legislacao_ano, l.situacao AS legislacao_situacao
    FROM legislacoes l
    WHERE (l.id IN (SELECT value FROM json_each(?)) OR l.slug IN (SELECT value FROM json_each(?)))${f.sql}`)
    .bind(JSON.stringify(ids), JSON.stringify(slugs), ...f.args).all();
  return results;
}

// Primeiros lugares por tipo de norma (decisão de Leo, 04/12/2026). Vale no grupo de topo: as
// normas de âmbito citado com a maior cobertura da pergunta (ou a lista inteira, se nenhuma
// tem âmbito citado). Nesse grupo, cada tipo tem o seu ranking (a ordem que a lista já traz):
// - decreto regulamentador, IN e lei: 1º decreto, 2º IN, 3º lei;
// - sem decreto: 1º lei, 2º IN; sem lei: 1º decreto, 2º IN; sem IN: 1º decreto, 2º lei;
//   um tipo só: o 1º dele;
// - nenhum dos três: as resoluções CONAMA e CEMA vêm primeiro, na ordem que já tinham.
// Com pesos das tags (Leo, 30/12/2026), o topo é só de quem trata do assunto (súmula ou nota verde) e
// tem ao menos metade do maior peso: a lei que só o define não passa à frente da norma que trata dele.
// Depois dos primeiros lugares, o resto segue a ordem da lista (a pontuação).
export function primeirosPorTipo(lista, cfg = prepararConfig()) {
  if (!lista.length) return lista;
  const nivel = (x) => x._nivel ?? (x.ambito_citado.length ? 2 : 0);
  const maior = Math.max(...lista.filter((x) => nivel(x) === nivel(lista[0])).map((x) => x.peso_tags ?? 0));
  const topo = lista.filter((x) => (!nivel(lista[0]) || (nivel(x) === nivel(lista[0]) && x._cobertura === lista[0]._cobertura))
    && (!lista[0]._assunto || (x._assunto && x.peso_tags >= maior / 2)));
  const noTopo = new Set(topo);
  const resto = lista.filter((x) => !noTopo.has(x));
  const grupo = (x) => cfg.grupoDe(x.legislacao_slug);
  const primeiro = (g) => topo.find((x) => grupo(x) === g);
  const [d, l, i] = [primeiro('decreto_reg'), primeiro('lei'), primeiro('in')];
  let cabeca;
  if (d || l || i) cabeca = (d && l ? [d, i, l] : d ? [d, i] : [l, i]).filter(Boolean);
  else cabeca = topo.filter((x) => grupo(x) === 'conama_cema');
  const usados = new Set(cabeca);
  return [...cabeca, ...topo.filter((x) => !usados.has(x)), ...resto];
}

// Monta a resposta a partir das normas candidatas e dos dispositivos que passaram da nota.
// - Norma de uso "dispositivo" (normas gerais): não vira linha; os dispositivos dela vão
//   para `dispositivos_gerais`, em ordem de nota.
// - As demais viram linha se o âmbito delas foi citado na pergunta, se a nota da norma
//   passa de NOTA_MINIMA_NORMA ou se têm dispositivo acima de NOTA_MINIMA. Ordem: âmbito
//   citado primeiro (entre elas, a que cobre mais palavras da pergunta); depois a nota da
//   norma (sem nota, ainda sem vetor, no fim); no empate, o melhor dispositivo.
// hibrida: { rrf: Map id → pontos da fusão, palavra: Map id → { posicao, ocorrencias } (só as que entram) }
export function agruparPorNorma(normas, notaNorma, dispositivos, cfg = prepararConfig(), citados = new Map(), q = '', descida = new Map(), hibrida = null) {
  // Cobertura: quantas palavras digitadas as expressões citadas explicam. Uma palavra que veio de
  // equivalência ou de termo geral conta pela palavra digitada que a trouxe (o conceito, não o sinônimo).
  const analise = analisarPergunta(q, cfg);
  const cobertura = (exprs) => (q ? coberturaDaPergunta(exprs, analise) : new Set(exprs.flatMap(radicais)).size);
  const porNorma = new Map();
  for (const d of dispositivos) {
    if (!porNorma.has(d.legislacao_id)) porNorma.set(d.legislacao_id, []);
    porNorma.get(d.legislacao_id).push(d);
  }
  const lista = [];
  const gerais = [];
  for (const n of normas) {
    const nota = notaNorma.has(n.id) ? arredondar(notaNorma.get(n.id)) : null;
    const disps = (porNorma.get(n.id) ?? []).sort((a, b) => b.nota - a.nota);
    const uso = cfg.usoDe(n.legislacao_slug);
    const peso = hibrida?.pesos?.get(n.legislacao_slug) ?? null;
    const pelasTags = !peso?.ampla && (peso?.soma ?? 0) >= PESO_MINIMO_TAGS; // vale também para a norma geral
    if (uso === 'dispositivo' && !pelasTags) { gerais.push(...disps); continue; }
    const direto = citados.get(n.legislacao_slug) ?? [];
    const ambito = direto.length ? direto : (descida.get(n.legislacao_slug) ?? []);
    const soma = peso?.soma || (ambito.length ? PESO_AMBITO : 0);
    // Corte pelo produto p·x (Leo, 31/12/2026). Norma ainda sem vetor não tem nota: só sai se também não tiver peso.
    if (cfg.tags?.length && (!soma || (nota !== null && soma * nota < CORTE_PRODUTO))) {
      if (uso === 'dispositivo') gerais.push(...disps); // os dispositivos da norma geral seguem a nota deles
      continue;
    }
    const doAssunto = peso?.expressoes ?? [];
    const nivel = direto.length || doAssunto.length ? 2 : ambito.length ? 1 : 0; // 2: termo digitado ou equivalente; 1: termo específico de um termo geral digitado
    const palavra = hibrida?.palavra?.get(n.id) ?? null;
    if (!ambito.length && !disps.length && !palavra && !pelasTags && !(nota !== null && nota >= NOTA_MINIMA_NORMA)) continue;
    const { id, ...campos } = n;
    lista.push({
      ...campos,
      nota,
      uso,
      ambito_citado: ambito,
      via_termo_geral: nivel === 1,
      por_palavra: palavra, // posição e ocorrências na busca por palavra (null: não está entre as primeiras)
      nota_unificada: nota === null ? null : arredondar(notaUnificada(nota, soma)), // a que aparece na tela
      peso_tags: soma, // soma dos pesos das tags citadas na pergunta (ou do âmbito)
      tags_citadas: peso?.tags ?? {},
      _rrf: hibrida?.rrf?.get(n.id) ?? null,
      _nivel: nivel,
      _assunto: doAssunto.length > 0,
      _cobertura: cobertura(nivel === 2 ? [...direto, ...doAssunto] : ambito),
      link: `${n.legislacao_slug}.html`,
      total_dispositivos: disps.length,
      dispositivos: disps.slice(0, MAX_DISPOSITIVOS_POR_NORMA),
    });
  }
  // Entre as de âmbito citado, vem antes a que cobre mais palavras da pergunta com as expressões
  // citadas ("loteamento em manancial": a norma de manancial com "loteamento manancial" cobre 2
  // palavras e passa à frente da de loteamento, que cobre 1); no empate, a nota.
  const chave = (x) => (hibrida?.rrf ? (x._rrf ?? 0) : (x.nota ?? -1));
  // Ordem: âmbito pelo termo digitado (ou equivalente), depois pela descida do termo geral, depois o resto.
  // Dentro de cada grupo, a nota unificada; no empate, o peso das tags e a fusão dos rankings.
  lista.sort((a, b) => b._nivel - a._nivel
    || b._cobertura - a._cobertura
    || notaUnificada(b.nota, b.peso_tags) - notaUnificada(a.nota, a.peso_tags)
    || b.peso_tags - a.peso_tags
    || chave(b) - chave(a) || (b.dispositivos[0]?.nota ?? 0) - (a.dispositivos[0]?.nota ?? 0));
  const ordenada = primeirosPorTipo(lista, cfg);
  return { normas: ordenada.map(({ _cobertura, _nivel, _rrf, _assunto, ...x }) => x), dispositivos_gerais: gerais.sort((a, b) => b.nota - a.nota) };
}

// Notas das normas para a pergunta: as do índice e, para as que ficaram fora do topK
// (vindas por dispositivo ou por âmbito citado), a nota exata pelo vetor guardado.
async function notasDasNormas(env, vetor, hits, ids) {
  const notaNorma = new Map(hits.map((h) => [h.id, h.nota]));
  const faltam = ids.filter((id) => !notaNorma.has(id));
  if (faltam.length) {
    const lotes = [];
    for (let i = 0; i < faltam.length; i += MAX_IDS_VECTORIZE) lotes.push(faltam.slice(i, i + MAX_IDS_VECTORIZE).map(String));
    const vetores = (await Promise.all(lotes.map((l) => env.VECTORIZE_NORMAS.getByIds(l)))).flatMap((v) => v ?? []);
    for (const v of vetores) if (v?.values) notaNorma.set(Number(v.id), cosseno(vetor, v.values));
  }
  return notaNorma;
}

// Fusão das duas listas de normas: por sentido (ordem da nota da súmula) e por palavra (ordem do
// BM25 do melhor dispositivo). A busca por palavra exige todos os termos (critério fixo); se falhar
// ou não houver termo, a fusão fica só com o sentido.
// Normas cuja súmula (ementa) tem todos os termos digitados (pelo radical, sem as palavras vazias),
// da súmula mais curta (mais focada no assunto) para a mais longa.
export async function normasPelaSumula(env, q, filtros) {
  const termos = [...new Set(radicais(q))];
  if (!termos.length) return [];
  const f = whereFiltrosNorma(filtros);
  const { results } = await env.DB.prepare(`SELECT l.id, l.ementa FROM legislacoes l WHERE l.ementa IS NOT NULL${f.sql}`).bind(...f.args).all();
  return results
    .filter((r) => { const w = new Set(radicais(r.ementa)); return termos.every((t) => w.has(t)); })
    .sort((a, b) => String(a.ementa).length - String(b.ementa).length);
}

export async function fusaoHibrida(env, q, filtros, hitsNormas) {
  const rrf = new Map();
  const somar = (id, pos) => rrf.set(id, (rrf.get(id) ?? 0) + 1 / (RRF_K + pos));
  [...hitsNormas].sort((a, b) => b.nota - a.nota).forEach((h, i) => somar(h.id, i + 1));
  const palavra = new Map();
  try {
    const sumula = await normasPelaSumula(env, q, filtros);
    sumula.forEach((n, i) => {
      rrf.set(n.id, (rrf.get(n.id) ?? 0) + PESO_SUMULA / (RRF_K + i + 1));
      if (i < ENTRAM_POR_SUMULA) palavra.set(n.id, { posicao: null, ocorrencias: 0, na_sumula: true });
    });
  } catch { /* sem a súmula, ficam as outras listas */ }
  const consulta = montarConsulta(q, 'simples');
  if (consulta) {
    try {
      const r = await buscarPorNorma(env, consulta.expressao, filtros, TOPK_PALAVRA);
      r.normas.forEach((n, i) => {
        if (n.legislacao_id == null) return;
        somar(n.legislacao_id, i + 1);
        const naSumula = palavra.get(n.legislacao_id)?.na_sumula ?? false;
        if (i < ENTRAM_POR_PALAVRA || naSumula) palavra.set(n.legislacao_id, { posicao: i + 1, ocorrencias: n.ocorrencias, na_sumula: naSumula });
      });
    } catch { /* sem a busca por palavra, fica a por sentido */ }
  }
  return { rrf, palavra };
}

export async function buscarPorSentido(env, q, filtros) {
  const [cfg, vetor] = await Promise.all([lerConfigSentido(env), vetorDaPergunta(env, q)]);
  const { diretos: citados, descida, sugestoes } = citacoesDaPergunta(q, cfg);
  const [hitsNormas, hitsDisp] = await Promise.all([notasDeNormas(env, vetor), notasPorSentido(env, vetor, filtros)]);
  const dispositivos = await dispositivosPorId(env, hitsDisp.filter((n) => n.nota >= NOTA_MINIMA), filtros);
  const hibrida = await fusaoHibrida(env, q, filtros, hitsNormas);
  hibrida.pesos = pesosDaPergunta(q, cfg);
  const porTags = [...hibrida.pesos].filter(([, p]) => !p.ampla && p.soma >= PESO_MINIMO_TAGS)
    .sort((a, b) => b[1].soma - a[1].soma).slice(0, 2 * MAX_NORMAS_SENTIDO).map(([slug]) => slug);
  const ids = [...new Set([
    ...hitsNormas.filter((h) => h.nota >= NOTA_MINIMA_NORMA).map((h) => h.id),
    ...dispositivos.map((d) => d.legislacao_id),
    ...hibrida.palavra.keys(),
  ])];
  const normas = await normasPorId(env, ids, filtros, [...new Set([...citados.keys(), ...descida.keys(), ...porTags])]);
  const notaNorma = await notasDasNormas(env, vetor, hitsNormas, normas.map((n) => n.id));
  const r = agruparPorNorma(normas, notaNorma, dispositivos, cfg, citados, q, descida, hibrida);
  const lista = r.normas.slice(0, MAX_NORMAS_SENTIDO);
  const gerais = r.dispositivos_gerais.slice(0, MAX_DISPOSITIVOS_GERAIS);
  return {
    nota_minima: NOTA_MINIMA, nota_minima_norma: NOTA_MINIMA_NORMA, corte_produto: CORTE_PRODUTO,
    total: lista.length + gerais.length, normas: lista, dispositivos_gerais: gerais,
    sugestoes_pesquisa: sugestoes, // termo geral, irmãos e relacionados: só sugestão, fora do resultado
  };
}

const ERRO_SIMPLES = 'Informe ao menos um termo com 2 caracteres ou mais.';const DICA_AVANCADA = 'Na consulta avançada use AND, OR, NOT, NEAR(termo1 termo2, 10), "frase exata", prefixo* e parênteses. '
  + 'Os operadores devem estar em MAIÚSCULAS e NOT não pode iniciar a expressão.';

// ── Calibração de termos: levantamento de dados para os pesos (Leo, 05/12/2026) ─────────
// A cada busca de Leo (com o token das lacunas), a biblioteca mostra uns 5 termos do vocabulário
// (/sentido/config.json: âmbitos, sinônimos, hierarquia, CNAE) sorteados por faixa de semelhança
// com a pergunta, e Leo marca a relação de cada um com a busca: equivalente, mais geral ou mais
// específico, parecido (irmão ou relacionado) ou sem relação. As respostas ficam em
// julgamentos_termos e viram, depois, dados de treino e propostas para sinonimos/hierarquia.
// Os vetores dos termos ficam no D1 (vetores_termos), quantizados em 8 bits (cosseno basta para
// sortear), e são mantidos pelo cron.
export const RELACOES_TERMO = new Set(['equivalente', 'geral_especifico', 'parecido', 'sem_relacao']);
const SQL_TABELA_VETORES_TERMOS = `CREATE TABLE IF NOT EXISTS vetores_termos (
  termo          TEXT PRIMARY KEY,
  vetor          TEXT NOT NULL,
  atualizado_em  TEXT NOT NULL DEFAULT (datetime('now'))
)`;
const SQL_TABELA_JULGAMENTOS = `CREATE TABLE IF NOT EXISTS julgamentos_termos (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  criado_em  TEXT NOT NULL DEFAULT (datetime('now')),
  pergunta   TEXT NOT NULL,
  modo       TEXT NOT NULL,
  termo      TEXT NOT NULL,
  nota       REAL,
  faixa      TEXT,
  relacao    TEXT NOT NULL
)`;
const MAX_TERMOS_POR_RODADA = 500;

// Vetor normalizado → 8 bits por dimensão, em base64 (1 KB por termo)
export function quantizar(v) {
  let n = 0;
  for (const x of v) n += x * x;
  n = Math.sqrt(n) || 1;
  const b = new Int8Array(v.length);
  for (let i = 0; i < v.length; i++) b[i] = Math.max(-127, Math.min(127, Math.round((v[i] / n) * 127)));
  let bin = '';
  for (const x of new Uint8Array(b.buffer)) bin += String.fromCharCode(x);
  return btoa(bin);
}
export function desquantizar(texto) {
  const bin = atob(texto);
  const b = new Int8Array(bin.length);
  for (let i = 0; i < bin.length; i++) b[i] = (bin.charCodeAt(i) << 24) >> 24;
  return b;
}

// Rodada do cron: vetores dos termos novos do vocabulário; apaga os que saíram.
export async function sincronizarTermos(env, maximo = MAX_TERMOS_POR_RODADA) {
  const cfg = await lerConfigSentido(env);
  if (!cfg.vocabulario.length) return { termos_indexados: 0, termos_removidos: 0 };
  await env.DB.prepare(SQL_TABELA_VETORES_TERMOS).run();
  const { results } = await env.DB.prepare('SELECT termo FROM vetores_termos').all();
  const existentes = new Set(results.map((r) => r.termo));
  const vocab = new Set(cfg.vocabulario);
  const sobrando = [...existentes].filter((t) => !vocab.has(t));
  if (sobrando.length) await env.DB.prepare('DELETE FROM vetores_termos WHERE termo IN (SELECT value FROM json_each(?))').bind(JSON.stringify(sobrando)).run();
  const faltam = cfg.vocabulario.filter((t) => !existentes.has(t)).slice(0, maximo);
  for (const lote of montarLotes(faltam)) {
    const vetores = await gerarVetores(env, lote);
    await env.DB.batch(lote.map((t, i) => env.DB.prepare('INSERT OR REPLACE INTO vetores_termos (termo, vetor) VALUES (?, ?)').bind(t, quantizar(vetores[i]))));
  }
  return { termos_indexados: faltam.length, termos_removidos: sobrando.length };
}

const TERMOS_CACHE = new WeakMap();
async function vetoresDosTermos(env) {
  const chave = env.DB;
  const c = TERMOS_CACHE.get(chave);
  if (c && Date.now() - c.em < 600000) return c.termos;
  await env.DB.prepare(SQL_TABELA_VETORES_TERMOS).run();
  const { results } = await env.DB.prepare('SELECT termo, vetor FROM vetores_termos').all();
  const termos = results.map((r) => ({ termo: r.termo, v: desquantizar(r.vetor) }));
  TERMOS_CACHE.set(chave, { termos, em: Date.now() });
  return termos;
}

// Sorteio por faixa, com média (m) e desvio padrão (dp) das notas de todo o vocabulário:
// 2 termos de nota alta (>= m + 2dp), 2 de nota média (m + dp a m + 2dp) e 1 de nota baixa
// (m a m + dp). Faixa sem termos bastantes é completada pela vizinha. Termos que já estão na
// pergunta ficam de fora.
export function sortearTermos(notas, q, quantos = { alta: 2, media: 2, baixa: 1 }, aleatorio = Math.random) {
  const dig = new Set(radicais(q));
  const candidatos = notas.filter((x) => !radicais(x.termo).every((w) => dig.has(w)));
  if (!candidatos.length) return { termos: [], media: null, desvio: null };
  const m = candidatos.reduce((s, x) => s + x.nota, 0) / candidatos.length;
  const dp = Math.sqrt(candidatos.reduce((s, x) => s + (x.nota - m) ** 2, 0) / candidatos.length);
  const faixas = {
    alta: candidatos.filter((x) => x.nota >= m + 2 * dp),
    media: candidatos.filter((x) => x.nota >= m + dp && x.nota < m + 2 * dp),
    baixa: candidatos.filter((x) => x.nota >= m && x.nota < m + dp),
  };
  const escolhidos = [];
  const usados = new Set();
  const sortear = (lista, n, faixa) => {
    const livres = lista.filter((x) => !usados.has(x.termo));
    for (let i = 0; i < n && livres.length; i++) {
      const [x] = livres.splice(Math.floor(aleatorio() * livres.length), 1);
      usados.add(x.termo);
      escolhidos.push({ termo: x.termo, nota: arredondar(x.nota), faixa });
    }
  };
  for (const f of ['alta', 'media', 'baixa']) sortear(faixas[f], quantos[f], f);
  const total = quantos.alta + quantos.media + quantos.baixa;
  for (const f of ['media', 'alta', 'baixa']) if (escolhidos.length < total) sortear(faixas[f], total - escolhidos.length, f);
  escolhidos.sort((a, b) => b.nota - a.nota);
  return { termos: escolhidos, media: arredondar(m), desvio: arredondar(dp) };
}

export async function termosParaCalibrar(env, q) {
  const [termos, vetor] = await Promise.all([vetoresDosTermos(env), vetorDaPergunta(env, q)]);
  return sortearTermos(termos.map((t) => ({ termo: t.termo, nota: cosseno(vetor, t.v) })), q);
}

export async function gravarJulgamentos(env, corpo) {
  const pergunta = String(corpo?.pergunta ?? '').trim().slice(0, 500);
  const modo = ['simples', 'avancado', 'sentido'].includes(corpo?.modo) ? corpo.modo : 'simples';
  const respostas = (Array.isArray(corpo?.respostas) ? corpo.respostas : []).slice(0, 20)
    .filter((r) => r && typeof r.termo === 'string' && r.termo.trim() && RELACOES_TERMO.has(r.relacao));
  if (!pergunta || !respostas.length) return 0;
  await env.DB.prepare(SQL_TABELA_JULGAMENTOS).run();
  await env.DB.batch(respostas.map((r) => env.DB.prepare('INSERT INTO julgamentos_termos (pergunta, modo, termo, nota, faixa, relacao) VALUES (?, ?, ?, ?, ?, ?)')
    .bind(pergunta, modo, r.termo.trim().slice(0, 200), Number.isFinite(r.nota) ? r.nota : null, ['alta', 'media', 'baixa'].includes(r.faixa) ? r.faixa : null, r.relacao)));
  return respostas.length;
}

const csvCampo = (v) => { const t = String(v ?? ''); return /[";\n]/.test(t) ? `"${t.replace(/"/g, '""')}"` : t; };

// ── Lacunas: buscas da faixa principal que não retornaram nenhuma norma ────────────────
// Só a busca agrupada sem slug grava (as chamadas com slug são a lista da norma e o
// localizador). A gravação roda em ctx.waitUntil e nunca atrasa nem derruba a busca.
// Não se guarda IP, user-agent nem qualquer dado pessoal: só o termo e os filtros.
const MIN_CARACTERES_LACUNA = 3;
const STATUS_LACUNA = new Set(['pendente', 'resolvido', 'ignorar']);
const ORDENS_LACUNAS = {
  ocorrencias: 'ocorrencias DESC, ultima_vez DESC',
  recente: 'ultima_vez DESC, ocorrencias DESC',
};

function filtrosParaRegistro(f) {
  const ativos = {};
  if (f.tipos.length) ativos.tipo_norma = f.tipos;
  if (f.esferas.length) ativos.esfera = f.esferas;
  if (f.anos.length) ativos.ano = f.anos;
  if (f.tipoDispositivo) ativos.tipo = f.tipoDispositivo;
  ativos.ocultar_revogados = f.ocultarRevogados;
  return JSON.stringify(ativos);
}

// condicao (opcional): função assíncrona; a lacuna só é gravada se ela devolver true
function registrarLacuna(env, ctx, termo, modo, filtros, condicao = null) {
  if (!ctx || typeof ctx.waitUntil !== 'function') return;
  const termoNormalizado = normalizar(termo); // minúsculas, sem acentos, espaços simples
  if (termoNormalizado.length < MIN_CARACTERES_LACUNA) return;
  const termoOriginal = String(termo ?? '').trim().slice(0, 300);
  const filtrosJson = filtrosParaRegistro(filtros);
  ctx.waitUntil((async () => {
    try {
      if (condicao && !(await condicao())) return;
      await env.DB.prepare(`INSERT INTO buscas_sem_resultado
        (termo_normalizado, termo_original, modo, filtros, ocorrencias, primeira_vez, ultima_vez, status)
        VALUES (?, ?, ?, ?, 1, datetime('now'), datetime('now'), 'pendente')
        ON CONFLICT (termo_normalizado, modo) DO UPDATE SET
          ocorrencias    = ocorrencias + 1,
          termo_original = excluded.termo_original,
          filtros        = excluded.filtros,
          ultima_vez     = datetime('now'),
          status         = CASE WHEN status = 'resolvido' THEN 'pendente' ELSE status END`)
        .bind(termoNormalizado, termoOriginal, modo, filtrosJson).run();
    } catch {
      // registrar a lacuna é acessório: falha aqui não pode afetar a resposta da busca
    }
  })());
}

// Comparação do token sem vazar o valor (nem em mensagem de erro)
function tokenValido(informado, esperado) {
  if (typeof esperado !== 'string' || esperado === '') return false;
  if (typeof informado !== 'string' || informado === '') return false;
  const a = new TextEncoder().encode(informado);
  const b = new TextEncoder().encode(esperado);
  let diferenca = a.length ^ b.length;
  const n = Math.max(a.length, b.length);
  for (let i = 0; i < n; i++) diferenca |= (a[i] ?? 0) ^ (b[i] ?? 0);
  return diferenca === 0;
}

// Token das lacunas no cabeçalho `Authorization: Bearer <token>` (não fica em logs nem em histórico)
// ou, como antes, em `?token=`. O cabeçalho vale só para a rota de diagnóstico.
function tokenDoPedido(request, url) {
  const cabecalho = request.headers.get('Authorization') ?? '';
  const m = /^Bearer\s+(.+)$/i.exec(cabecalho.trim());
  return m ? m[1].trim() : url.searchParams.get('token');
}

const escaparHtml = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

async function listarLacunas(env, status, ordem) {
  const filtroStatus = status === 'todos' ? 'todos' : (STATUS_LACUNA.has(status) ? status : 'pendente');
  const nomeOrdem = ORDENS_LACUNAS[ordem] ? ordem : 'ocorrencias';
  const campos = 'id, termo_original, termo_normalizado, modo, filtros, ocorrencias, primeira_vez, ultima_vez, status, observacao';
  const sql = filtroStatus === 'todos'
    ? `SELECT ${campos} FROM buscas_sem_resultado ORDER BY ${ORDENS_LACUNAS[nomeOrdem]}`
    : `SELECT ${campos} FROM buscas_sem_resultado WHERE status = ? ORDER BY ${ORDENS_LACUNAS[nomeOrdem]}`;
  const stmt = env.DB.prepare(sql);
  const { results } = filtroStatus === 'todos' ? await stmt.all() : await stmt.bind(filtroStatus).all();
  return { filtroStatus, ordem: nomeOrdem, resultados: results };
}

function csvLacunas(resultados) {
  const celula = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`;
  const linhas = [['termo', 'modo', 'filtros', 'ocorrencias', 'primeira_vez', 'ultima_vez', 'status', 'observacao'].map(celula).join(',')];
  for (const r of resultados) {
    linhas.push([r.termo_original, r.modo, r.filtros, r.ocorrencias, r.primeira_vez, r.ultima_vez, r.status, r.observacao].map(celula).join(','));
  }
  return linhas.join('\r\n') + '\r\n';
}

function paginaLacunas(resultados, { filtroStatus, ordem, token }) {
  const t = encodeURIComponent(token);
  const link = (status, ord) => `/api/lacunas?token=${t}&status=${encodeURIComponent(status)}&ordem=${encodeURIComponent(ord)}`;
  const aba = (valor, rotulo) => `<a class="aba${filtroStatus === valor ? ' ativa' : ''}" href="${link(valor, ordem)}">${rotulo}</a>`;
  const ordenacao = (valor, rotulo) => `<a class="aba${ordem === valor ? ' ativa' : ''}" href="${link(filtroStatus, valor)}">${rotulo}</a>`;
  const acao = `/api/lacunas?token=${t}&status=${encodeURIComponent(filtroStatus)}&ordem=${encodeURIComponent(ordem)}`;

  const linhas = resultados.map((r) => {
    const botoes = ['resolvido', 'ignorar', 'pendente'].map((s) =>
      `<button type="submit" name="status" value="${s}"${r.status === s ? ' disabled' : ''}>${s}</button>`).join('');
    return `<tr>
      <td><strong>${escaparHtml(r.termo_original)}</strong><div class="sub">${escaparHtml(r.termo_normalizado)}</div></td>
      <td>${escaparHtml(r.modo)}</td>
      <td class="sub">${escaparHtml(r.filtros)}</td>
      <td class="num">${escaparHtml(r.ocorrencias)}</td>
      <td class="sub">${escaparHtml(r.primeira_vez)}<br>${escaparHtml(r.ultima_vez)}</td>
      <td>${escaparHtml(r.status)}</td>
      <td>
        <form method="post" action="${acao}">
          <input type="hidden" name="id" value="${escaparHtml(r.id)}">
          <input type="hidden" name="voltar_status" value="${escaparHtml(filtroStatus)}">
          <input type="hidden" name="voltar_ordem" value="${escaparHtml(ordem)}">
          <input class="obs" name="observacao" value="${escaparHtml(r.observacao)}" placeholder="observação">
          <div class="botoes">${botoes}</div>
        </form>
      </td>
    </tr>`;
  }).join('\n');

  return `<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Lacunas da biblioteca</title>
<style>
  body { font: 14px/1.45 system-ui, sans-serif; margin: 24px; color: #1f2933; }
  h1 { font-size: 20px; margin: 0 0 4px; }
  p.intro { margin: 0 0 16px; color: #52606d; }
  .abas { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin-bottom: 16px; }
  .aba { padding: 4px 10px; border: 1px solid #cbd2d9; border-radius: 999px; text-decoration: none; color: #1f2933; }
  .aba.ativa { background: #1f2933; color: #fff; border-color: #1f2933; }
  table { border-collapse: collapse; width: 100%; }
  th, td { border-bottom: 1px solid #e4e7eb; padding: 8px; text-align: left; vertical-align: top; }
  th { background: #f5f7fa; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }
  .sub { color: #7b8794; font-size: 12px; }
  .num { text-align: right; font-variant-numeric: tabular-nums; }
  .obs { width: 100%; box-sizing: border-box; margin-bottom: 4px; }
  .botoes { display: flex; gap: 4px; }
  button { font: inherit; padding: 2px 8px; cursor: pointer; }
  button[disabled] { opacity: .45; cursor: default; }
  .vazio { padding: 24px; text-align: center; color: #7b8794; }
</style>
</head>
<body>
<h1>Lacunas da biblioteca</h1>
<p class="intro">Buscas da faixa principal que não retornaram nenhuma norma. Datas em UTC.</p>
<div class="abas">
  ${aba('pendente', 'Pendentes')}${aba('resolvido', 'Resolvidas')}${aba('ignorar', 'Ignoradas')}${aba('todos', 'Todas')}
  <span style="width:12px"></span>
  ${ordenacao('ocorrencias', 'Mais buscadas')}${ordenacao('recente', 'Mais recentes')}
  <span style="width:12px"></span>
  <a class="aba" href="/api/lacunas.csv?token=${t}&status=${encodeURIComponent(filtroStatus)}&ordem=${encodeURIComponent(ordem)}">Baixar CSV</a>
</div>
<table>
<thead><tr><th>Termo</th><th>Modo</th><th>Filtros</th><th>Ocorr.</th><th>Primeira / última</th><th>Status</th><th>Ação</th></tr></thead>
<tbody>
${linhas || '<tr><td colspan="7" class="vazio">Nenhuma busca sem resultado neste filtro.</td></tr>'}
</tbody>
</table>
</body>
</html>`;
}

async function api(request, env, url, ctx) {
  // GET /api/buscar?q=&modo=simples|avancado + filtros
  //   &agrupar=norma → uma linha por norma; &slug= → dispositivos de uma norma (com &offset=)
  if (url.pathname === '/api/buscar' && request.method === 'GET') {
    const sp = url.searchParams;
    // modo=sentido: sugestões por semelhança de sentido, uma linha por norma com os dispositivos dela
    if (sp.get('modo') === 'sentido') {
      const q = String(sp.get('q') ?? '').trim();
      if (!/[\p{L}\p{N}]{2}/u.test(q)) return Response.json({ erro: 'Escreva a pergunta ou o assunto que procura.' }, { status: 400 });
      const filtros = await filtrosDaBusca(env, Object.fromEntries(sp));
      const corpo = await buscarPorSentido(env, q, filtros);
      // durante a carga inicial (ou depois de uma recarga do D1) "nenhuma sugestão" pode ser só
      // falta de vetor: a lacuna só é gravada com a carga completa
      // lacuna=0: avaliação pelo gabarito (scripts/avaliar_sentido.py), que não é lacuna da base
      if (corpo.total === 0 && sp.get('lacuna') !== '0') registrarLacuna(env, ctx, q, 'sentido', filtros, () => cargaCompleta(env));
      return Response.json({ modo: 'sentido', query: q, ...corpo });
    }
    const consulta = montarConsulta(sp.get('q'), sp.get('modo'));
    if (!consulta) return Response.json({ erro: sp.get('modo') === 'avancado' ? 'Escreva a expressão da consulta avançada.' : ERRO_SIMPLES }, { status: 400 });
    const filtros = await filtrosDaBusca(env, Object.fromEntries(sp));
    const slug = sp.get('slug');
    const inteiro = (nome, padrao, teto) => Math.min(parseInt(sp.get(nome) || String(padrao), 10) || padrao, teto);
    const cabecalho = { modo: consulta.modo, query: sp.get('q'), consulta_executada: consulta.expressao, termos: consulta.termos };
    let corpo;
    if (slug) {
      const offset = Number(sp.get('offset') || '0');
      if (!Number.isSafeInteger(offset) || offset < 0) return Response.json({ erro: 'Deslocamento inválido.' }, { status: 400 });
      corpo = await buscarNaNorma(env, consulta.expressao, filtros, slug, offset);
    } else if (sp.get('agrupar') === 'norma') {
      const faixas = consulta.modo === 'simples' ? await faixasDaConsulta(env, sp.get('q'), filtros) : null;
      corpo = await buscarPorNorma(env, consulta.expressao, filtros, inteiro('limit', 100, 300), faixas);
      // faixa principal da biblioteca: só aqui a busca sem resultado vira lacuna
      if (corpo.total_normas === 0) registrarLacuna(env, ctx, sp.get('q'), consulta.modo, filtros);
    } else {
      corpo = await buscar(env, consulta.expressao, filtros, inteiro('limit', 20, 100));
    }
    return Response.json({ ...cabecalho, ...corpo });
  }

  // POST /api/buscar-avancado (body: q + filtros + limit): mantido para quem já usa
  if (url.pathname === '/api/buscar-avancado' && request.method === 'POST') {
    let body;
    try { body = await request.json(); } catch { return Response.json({ erro: 'Corpo JSON inválido.' }, { status: 400 }); }
    const consulta = montarConsulta(body?.q, 'avancado');
    if (!consulta) return Response.json({ erro: 'Campo "q" é obrigatório.', dica: DICA_AVANCADA }, { status: 400 });
    const corpo = await buscar(env, consulta.expressao, await filtrosDaBusca(env, body), Math.min(parseInt(body.limit, 10) || 50, 100));
    return Response.json({ modo: 'avancado', query: body.q, consulta_executada: consulta.expressao, termos: consulta.termos, ...corpo });
  }

  // GET /api/filtros: valores disponíveis para os filtros, com o número de normas
  if (url.pathname === '/api/filtros' && request.method === 'GET') {
    const contar = (col, ordem) => env.DB.prepare(`SELECT ${col} AS valor, COUNT(*) AS total FROM legislacoes
      WHERE ${col} IS NOT NULL AND ${col} <> '' GROUP BY ${col} ORDER BY ${col} ${ordem}`).all();
    const [tipos, esferas, anos] = await Promise.all([contar('tipo_norma', 'ASC'), contar('esfera', 'ASC'), contar('ano', 'DESC')]);
    return Response.json({ tipos: tipos.results, esferas: esferas.results, anos: anos.results });
  }

  if (url.pathname.startsWith('/api/legislacao/') && request.method === 'GET') {
    const slug = decodeURIComponent(url.pathname.split('/api/legislacao/')[1]);
    const { results } = await env.DB.prepare(`
      SELECT l.nome, l.ementa, l.slug, l.categoria, l.data_publicacao, l.situacao,
             d.tipo, d.rotulo, d.texto, d.estrutura, d.id_html, d.revogado, d.ordem
      FROM legislacoes l
      LEFT JOIN dispositivos d ON d.legislacao_id = l.id
      WHERE l.slug = ?
      ORDER BY d.ordem ASC`).bind(slug).all();
    if (results.length === 0) return Response.json({ erro: 'Legislação não encontrada' }, { status: 404 });
    const [p] = results;
    return Response.json({
      nome: p.nome, ementa: p.ementa, slug: p.slug, categoria: p.categoria,
      data_publicacao: p.data_publicacao, situacao: p.situacao,
      dispositivos: results.filter((r) => r.rotulo !== null).map((r) => ({
        tipo: r.tipo, rotulo: rotuloCompleto(r.rotulo, r.id_html), texto: r.texto, estrutura: r.estrutura,
        id_html: r.id_html, revogado: r.revogado, ordem: r.ordem,
        link: r.id_html ? `${r.slug}.html#${r.id_html}` : `${r.slug}.html`,
      })),
    });
  }

  if (url.pathname === '/api/listar' && request.method === 'GET') {
    const { results } = await env.DB.prepare(`
      SELECT l.id, l.nome, l.ementa, l.slug, l.categoria, l.data_publicacao, l.situacao,
             COUNT(d.id) AS total_dispositivos
      FROM legislacoes l
      LEFT JOIN dispositivos d ON d.legislacao_id = l.id
      GROUP BY l.id
      ORDER BY l.nome ASC`).all();
    return Response.json({ total: results.length, legislacoes: results });
  }

  if (url.pathname.startsWith('/api/estrutura/') && request.method === 'GET') {
    const slug = decodeURIComponent(url.pathname.split('/api/estrutura/')[1]);
    const { results } = await env.DB.prepare(`
      SELECT DISTINCT d.estrutura
      FROM dispositivos d
      JOIN legislacoes l ON l.id = d.legislacao_id
      WHERE l.slug = ? AND d.estrutura IS NOT NULL
      ORDER BY d.ordem ASC`).bind(slug).all();
    return Response.json({ slug, estrutura: results.map((r) => r.estrutura) });
  }

  // GET /api/sentido-diagnostico?token=...&q=[&n=50][&esperadas=slug1,slug2]  (calibração da nota mínima)
  // O token também pode vir no cabeçalho `Authorization: Bearer <token>`.
  // As n primeiras notas de normas (padrão 10, até TOPK_NORMAS) e as 5 de dispositivos, SEM o corte,
  // e quantos já têm vetor. Com `esperadas`, a nota exata e a posição de cada norma pedida, mesmo
  // fora das n primeiras (usado por scripts/avaliar_sentido.py --calibrar).
  if (url.pathname === '/api/sentido-diagnostico' && request.method === 'GET') {
    const token = tokenDoPedido(request, url);
    if (!tokenValido(token, env.LACUNAS_TOKEN)) return new Response('Não encontrado', { status: 404 });
    const q = String(url.searchParams.get('q') ?? '').trim();
    const filtros = lerFiltros(Object.fromEntries(url.searchParams));
    let primeiras = [], normas = [], ambitos = {}, esperadas = [], ambitosDescida = {}, sugestoesPesquisa = [];
    if (q) {
      const cfg = await lerConfigSentido(env);
      const cit = citacoesDaPergunta(q, cfg);
      ambitos = Object.fromEntries(cit.diretos);
      ambitosDescida = Object.fromEntries(cit.descida);
      sugestoesPesquisa = cit.sugestoes;
      const vetor = await vetorDaPergunta(env, q);
      const n = Math.min(Math.max(parseInt(url.searchParams.get('n') ?? '10', 10) || 10, 1), TOPK_NORMAS);
      const [hitsNormas, hitsDisp] = await Promise.all([notasDeNormas(env, vetor, n), notasPorSentido(env, vetor, filtros, 5)]);
      primeiras = await dispositivosPorId(env, hitsDisp, { ...filtros, ocultarRevogados: false });
      const semFiltro = { ...filtros, ocultarRevogados: false };
      const porId = new Map((await normasPorId(env, hitsNormas.map((h) => h.id), semFiltro)).map((x) => [x.id, x]));
      normas = hitsNormas.filter((h) => porId.has(h.id)).map((h) => ({ nota: arredondar(h.nota), passa: h.nota >= NOTA_MINIMA_NORMA, norma: porId.get(h.id).legislacao_slug, uso: cfg.usoDe(porId.get(h.id).legislacao_slug), situacao: porId.get(h.id).legislacao_situacao ?? 'vigente', ementa: porId.get(h.id).legislacao_ementa }));
      const pedidas = String(url.searchParams.get('esperadas') ?? '').split(',').map((x) => x.trim()).filter(Boolean).slice(0, 20);
      if (pedidas.length) {
        const achadas = await normasPorId(env, [], semFiltro, pedidas);
        const notas = await notasDasNormas(env, vetor, hitsNormas, achadas.map((x) => x.id));
        const posicao = new Map(hitsNormas.map((h, i) => [h.id, i + 1]));
        esperadas = pedidas.map((slug) => {
          const x = achadas.find((a) => a.legislacao_slug === slug);
          if (!x) return { norma: slug, encontrada: false };
          const nota = notas.has(x.id) ? arredondar(notas.get(x.id)) : null;  // null: norma ainda sem vetor
          return { norma: slug, encontrada: true, nota, posicao: posicao.get(x.id) ?? null, uso: cfg.usoDe(slug), situacao: x.legislacao_situacao ?? 'vigente', ambito_citado: slug in ambitos };
        });
      }
    }
    await criarTabelaVetores(env);
    await criarTabelaVetoresNormas(env);
    const cobertura = await env.DB.prepare(`SELECT (SELECT COUNT(*) FROM vetores) AS indexados, (SELECT COUNT(*) FROM dispositivos) AS dispositivos,
      (SELECT COUNT(*) FROM vetores_normas) AS normas_indexadas, (SELECT COUNT(*) FROM legislacoes) AS normas`).first();
    return Response.json({
      query: q, nota_minima: NOTA_MINIMA, nota_minima_norma: NOTA_MINIMA_NORMA, cobertura,
      ambitos_citados: ambitos,
      ambitos_por_termo_geral: ambitosDescida,
      sugestoes_pesquisa: sugestoesPesquisa,
      normas,
      esperadas,
      primeiras: primeiras.map((r) => ({ nota: r.nota, passa: r.nota >= NOTA_MINIMA, norma: r.legislacao_slug, dispositivo: r.dispositivo_rotulo, link: r.link, texto: String(r.dispositivo_texto ?? '').slice(0, 200) })),
    }, { headers: { 'Cache-Control': 'no-store' } });
  }

  // GET /api/lacunas?token=...&status=pendente|resolvido|ignorar|todos&ordem=ocorrencias|recente
  if (url.pathname === '/api/lacunas' && request.method === 'GET') {
    const token = url.searchParams.get('token');
    if (!tokenValido(token, env.LACUNAS_TOKEN)) return new Response('Não encontrado', { status: 404 });
    const { filtroStatus, ordem, resultados } = await listarLacunas(env, url.searchParams.get('status') || 'pendente', url.searchParams.get('ordem') || 'ocorrencias');
    return new Response(paginaLacunas(resultados, { filtroStatus, ordem, token }), {
      headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' },
    });
  }

  // GET /api/especificar?q= → termos do vocabulário que casam com o digitado (passo "Especifique:")
  if (url.pathname === '/api/especificar' && request.method === 'GET') {
    const q = String(url.searchParams.get('q') ?? '').trim();
    if (!q) return Response.json({ erro: 'Informe q.' }, { status: 400 });
    const cfg = await lerConfigSentido(env);
    return Response.json({ pergunta: q, opcoes: termosParaEspecificar(q, cfg) }, { headers: { 'Cache-Control': 'no-store' } });
  }

  // GET /api/calibrar-termos?token=...&q=  → termos sorteados por faixa de semelhança
  // POST /api/calibrar-termos?token=...    (JSON: pergunta, modo, respostas[{termo, nota, faixa, relacao}])
  // GET /api/calibrar-termos.csv?token=... → todas as respostas
  if (url.pathname === '/api/calibrar-termos' || url.pathname === '/api/calibrar-termos.csv') {
    if (!tokenValido(url.searchParams.get('token'), env.LACUNAS_TOKEN)) return new Response('Não encontrado', { status: 404 });
    const semCache = { 'Cache-Control': 'no-store' };
    if (url.pathname.endsWith('.csv') && request.method === 'GET') {
      await env.DB.prepare(SQL_TABELA_JULGAMENTOS).run();
      const { results } = await env.DB.prepare('SELECT id, criado_em, pergunta, modo, termo, nota, faixa, relacao FROM julgamentos_termos ORDER BY id').all();
      const campos = ['id', 'criado_em', 'pergunta', 'modo', 'termo', 'nota', 'faixa', 'relacao'];
      const csv = '\uFEFF' + [campos.join(';'), ...results.map((r) => campos.map((c) => csvCampo(r[c])).join(';'))].join('\n') + '\n';
      return new Response(csv, { headers: { ...semCache, 'Content-Type': 'text/csv; charset=utf-8', 'Content-Disposition': 'attachment; filename="calibracao-termos.csv"' } });
    }
    if (request.method === 'GET') {
      const q = String(url.searchParams.get('q') ?? '').trim();
      if (!q) return Response.json({ erro: 'Informe q.' }, { status: 400, headers: semCache });
      return Response.json({ pergunta: q, ...(await termosParaCalibrar(env, q)) }, { headers: semCache });
    }
    if (request.method === 'POST') {
      let corpo;
      try { corpo = await request.json(); } catch { return Response.json({ erro: 'Corpo inválido.' }, { status: 400, headers: semCache }); }
      const gravadas = await gravarJulgamentos(env, corpo);
      return Response.json({ gravadas }, { status: gravadas ? 200 : 400, headers: semCache });
    }
  }

  // GET /api/lacunas.csv?token=... (mesmos filtros da tela)
  if (url.pathname === '/api/lacunas.csv' && request.method === 'GET') {
    const token = url.searchParams.get('token');
    if (!tokenValido(token, env.LACUNAS_TOKEN)) return new Response('Não encontrado', { status: 404 });
    const { resultados } = await listarLacunas(env, url.searchParams.get('status') || 'pendente', url.searchParams.get('ordem') || 'ocorrencias');
    return new Response(csvLacunas(resultados), {
      headers: {
        'Content-Type': 'text/csv; charset=utf-8',
        'Content-Disposition': 'attachment; filename="lacunas-biblioteca.csv"',
        'Cache-Control': 'no-store',
      },
    });
  }

  // POST /api/lacunas?token=... (form: id, status, observacao) → volta para a tela
  if (url.pathname === '/api/lacunas' && request.method === 'POST') {
    const token = url.searchParams.get('token');
    if (!tokenValido(token, env.LACUNAS_TOKEN)) return new Response('Não encontrado', { status: 404 });
    let form;
    try { form = await request.formData(); } catch { return Response.json({ erro: 'Corpo inválido.' }, { status: 400 }); }
    const id = parseInt(form.get('id'), 10);
    const status = String(form.get('status') ?? '');
    if (!Number.isSafeInteger(id) || !STATUS_LACUNA.has(status)) return Response.json({ erro: 'Status inválido.' }, { status: 400 });
    const observacao = String(form.get('observacao') ?? '').slice(0, 2000);
    await env.DB.prepare('UPDATE buscas_sem_resultado SET status = ?, observacao = ? WHERE id = ?')
      .bind(status, observacao || null, id).run();
    const voltarStatus = String(form.get('voltar_status') ?? 'pendente');
    const voltarOrdem = String(form.get('voltar_ordem') ?? 'ocorrencias');
    return Response.redirect(`${url.origin}/api/lacunas?token=${encodeURIComponent(token)}&status=${encodeURIComponent(voltarStatus)}&ordem=${encodeURIComponent(voltarOrdem)}`, 303);
  }

  if (url.pathname === '/api' || url.pathname === '/api/') {
    return Response.json({
      servico: 'Biblioteca de Legislação Ambiental',

      consulta: {
        simples: 'Termos separados por espaço. Acentos e palavras vazias (de, para, com...) são removidos e todos os termos restantes, no singular ou no plural, precisam aparecer no dispositivo. A expressão inteira e os termos próximos vêm primeiro.',
        avancado: 'Expressão FTS5 livre: AND, OR, NOT, NEAR(a b, N), "frase", prefixo*, parênteses.',
        sentido: `Sugestões por semelhança de sentido (vetores bge-m3). normas: uma linha por norma de tema definido (uso "norma" ou "ambos"), com âmbito citado na pergunta primeiro e depois pela nota unificada (nota de sentido + peso das tags), e os dispositivos dela abaixo; só entra norma com peso_tags × nota >= ${CORTE_PRODUTO}. dispositivos_gerais: dispositivos de normas gerais (uso "dispositivo") com nota >= ${NOTA_MINIMA}. lacuna=0 não grava a busca vazia nas lacunas.`,
      },
      endpoints: {
        'GET /api/buscar?q=termos': 'Consulta (params: modo=simples|avancado|sentido, tipo_norma, esfera, ano, tipo, ocultar_revogados, limit, agrupar=norma, slug, offset)',
        'POST /api/buscar-avancado': 'Consulta avançada (body: q, tipo_norma, esfera, ano, tipo, ocultar_revogados, limit)',
        'GET /api/filtros': 'Valores disponíveis para os filtros (tipo de norma, esfera, ano)',
        'GET /api/especificar?q=termos': 'Termos do vocabulário que casam com o digitado (passo "Especifique:" da busca por sentido)',
        'GET /api/legislacao/:slug': 'Dispositivos de uma legislação',
        'GET /api/listar': 'Lista todas as legislações',
        'GET /api/estrutura/:slug': 'Estrutura hierárquica',
      },
    });
  }

  return Response.json({ erro: 'Rota não encontrada' }, { status: 404 });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/api' || url.pathname.startsWith('/api/')) {
      try {
        return await api(request, env, url, ctx);
      } catch (err) {
        const fts = /fts5|syntax|MATCH|no such column/i.test(String(err?.message));
        return Response.json(
          fts ? { erro: 'Expressão de busca inválida.', dica: DICA_AVANCADA } : { erro: 'Erro ao consultar a base.' },
          { status: fts ? 400 : 500 },
        );
      }
    }
    return env.ASSETS.fetch(request);
  },

  // Cron (wrangler.jsonc, a cada 2 min): mantém os vetores iguais ao D1. Enquanto a carga
  // não está completa (carga inicial ou recarga do D1), roda em toda chamada; depois, só nos
  // minutos múltiplos de 10, para não ler o D1 inteiro a cada 2 minutos.
  async scheduled(controller, env, ctx) {
    ctx.waitUntil((async () => {
      if (deveSincronizar(controller.scheduledTime) || !(await cargaCompleta(env))) {
        const r = await sincronizarVetores(env);
        if (r.indexados || r.removidos || r.normas_indexadas || r.normas_removidas) {
          console.log(`vetores: ${r.indexados} indexados, ${r.removidos} removidos; normas: ${r.normas_indexadas} indexadas, ${r.normas_removidas} removidas`);
        }
      }
      try {
        const t = await sincronizarTermos(env);
        if (t.termos_indexados || t.termos_removidos) console.log(`termos: ${t.termos_indexados} indexados, ${t.termos_removidos} removidos`);
      } catch (e) { console.log(`termos: ${e.message}`); }
    })());
  },
};
