// ============================================================
// Lê a página HTML de uma norma (html/<slug>.html) e devolve a linha de
// `legislacoes` e os dispositivos para `dispositivos`.
// Mesma lógica da carga manual (biblioteca-legislacao-d1-v2/scripts/
// import-legislacao.mjs), trazida para o repositório em 11/12/2026.
// ============================================================

import * as cheerio from 'cheerio';
import { parseFrontmatter, extrairMetadados } from './frontmatter.mjs';

const MESES = {
  'janeiro': '01', 'fevereiro': '02', 'março': '03', 'abril': '04',
  'maio': '05', 'junho': '06', 'julho': '07', 'agosto': '08',
  'setembro': '09', 'outubro': '10', 'novembro': '11', 'dezembro': '12'
};

function parseCategoria(nome) {
  const m = nome.match(/(federal|estadual|municipal)/i);
  return m ? m[1].toLowerCase() : null;
}

function parseDataPublicacao(nome) {
  const m = nome.match(/de (\d{1,2}) de ([a-zç]+) de (\d{4})/i);
  if (m) {
    const mes = MESES[m[2].toLowerCase()];
    if (mes) return `${m[3]}-${mes}-${m[1].padStart(2, '0')}`;
  }
  return null;
}

function getTipo(id) {
  if (id === 'preambulo') return 'preambulo';
  if (id === 'fecho') return 'fecho';
  if (id.includes('_ali')) return 'alinea';
  if (id.includes('_inc')) return 'inciso';
  if (id.includes('_par1u')) return 'paragrafo_unico';
  if (id.includes('_par')) return 'paragrafo';
  if (/^art\d+$/.test(id)) return 'caput';
  return 'dispositivo';
}

// Texto do elemento sem os sub-dispositivos (details), os controles de
// nível (.niveis) e as notas de alteração (.nota).
function extractText($el) {
  const $c = $el.clone();
  $c.find('details').remove();
  $c.find('.niveis').remove();
  $c.find('.nota').remove();
  $c.find('math[alttext]').each((_, el) => {
    // Nó de texto, nunca interpretar o atributo como HTML.
    const $math = $c.find('math[alttext]').filter((_, m) => m === el);
    const texto = $math.attr('alttext');
    $math.replaceWith(cheerio.load('<span></span>')('span').text(texto));
  });
  return $c.text().replace(/\s+/g, ' ').trim();
}

/** Metadados a partir do texto do .md (frontmatter); null se não houver. */
export function metadadosDoMarkdown(textoMd, slug) {
  const { dados } = parseFrontmatter(textoMd);
  return Object.keys(dados).length ? extrairMetadados(dados, slug) : null;
}

/**
 * @param {string} html      conteúdo de html/<slug>.html
 * @param {string} slug      nome do arquivo sem extensão
 * @param {object|null} metaExterna  metadados do .md (preferidos)
 */
export function parseNorma(html, slug, metaExterna) {
  const { dados: fm, corpo } = parseFrontmatter(html);
  const $ = cheerio.load(corpo);

  const meta = metaExterna || extrairMetadados(fm, slug);

  const nome = meta.nome || $('title').text().trim() || slug;
  const ementa = meta.ementa || $('p.ementa').text().replace(/^.*?Ementa:\s*/, '').trim();
  const situacao = meta.situacao || $('.situacao').text().trim() || 'vigente';
  const dataPublicacao = meta.dataPublicacao || parseDataPublicacao(nome);
  const esfera = meta.esfera || parseCategoria(nome);
  const ano = meta.ano ||
    (dataPublicacao ? parseInt(String(dataPublicacao).slice(0, 4), 10) : null);

  const dispositivos = [];
  let ordem = 0;

  if (ementa) {
    dispositivos.push({ tipo: 'ementa', rotulo: 'Ementa', texto: ementa,
      estrutura: null, id_html: null, revogado: 0, ordem: ordem++ });
  }

  const $pre = $('#preambulo');
  if ($pre.length) {
    const t = extractText($pre.children('.corpo'));
    if (t) dispositivos.push({ tipo: 'preambulo', rotulo: 'Preâmbulo', texto: t,
      estrutura: null, id_html: 'preambulo', revogado: 0, ordem: ordem++ });
  }

  function walk($container, contexto) {
    $container.children('details').each((_, el) => processElement($(el), contexto));
  }

  function processElement($el, contexto) {
    const cls = $el.attr('class') || '';
    const id = $el.attr('id') || '';
    if (cls.includes('extra') || cls.includes('anexo')) return;

    if (cls.includes('estrutura')) {
      const titulo = $el.children('summary').text().trim();
      walk($el.children('.corpo'), [...contexto, titulo]);
    } else if (cls.includes('art')) {
      processArtigo($el, contexto);
    } else if (cls.includes('disp') && id !== 'preambulo' && id !== 'fecho') {
      processDispositivo($el, contexto);
    }
  }

  function processArtigo($art, contexto) {
    const artId = $art.attr('id') || '';
    const rotulo = $art.children('summary').text().trim();
    const estrut = contexto.length ? contexto.join(' > ') : null;
    const revog = ($art.attr('class') || '').includes('revogado') ? 1 : 0;

    const $corpo = $art.children('.corpo');
    const $cpt = $corpo.children('.cpt');
    const caputText = $cpt.length ? extractText($cpt) : extractText($corpo);

    if (caputText) {
      dispositivos.push({ tipo: 'caput', rotulo, texto: caputText,
        estrutura: estrut, id_html: artId, revogado: revog, ordem: ordem++ });
    }
    if ($cpt.length) {
      $cpt.children('details.disp').each((_, d) => processDispositivo($(d), contexto));
    }
    $corpo.children('details.disp').each((_, d) => processDispositivo($(d), contexto));
  }

  function processDispositivo($disp, contexto) {
    const dispId = $disp.attr('id') || '';
    const title = $disp.children('summary').attr('title') || '';
    const text = $disp.children('summary').text().trim();
    const rotulo = title || text;
    const estrut = contexto.length ? contexto.join(' > ') : null;
    const revog = ($disp.attr('class') || '').includes('revogado') ? 1 : 0;
    const corpo = extractText($disp.children('.corpo'));

    if (corpo) {
      dispositivos.push({ tipo: getTipo(dispId), rotulo, texto: corpo,
        estrutura: estrut, id_html: dispId, revogado: revog, ordem: ordem++ });
    }
    $disp.children('.corpo').children('details.disp')
      .each((_, c) => processDispositivo($(c), contexto));
  }

  walk($('main'), []);

  const $fec = $('#fecho');
  if ($fec.length) {
    const t = extractText($fec.children('.corpo'));
    if (t) dispositivos.push({ tipo: 'fecho', rotulo: 'Fecho', texto: t,
      estrutura: null, id_html: 'fecho', revogado: 0, ordem: ordem++ });
  }

  return {
    nome,
    ementa,
    slug: meta.slug || $('h1').attr('id') || slug,
    arquivo: `${slug}.html`,
    categoria: esfera, // coluna antiga, mantida por compatibilidade
    dataPublicacao,
    situacao,
    tipoNorma: meta.tipoNorma,
    tipoSlug: meta.tipoSlug,
    esfera,
    uf: meta.uf,
    ano,
    orgao: meta.orgao,
    apelido: meta.apelido,
    revogado: meta.revogado,
    tags: meta.tags,
    atividades: meta.atividades,
    dispositivos
  };
}
