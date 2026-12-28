// ============================================================
// Leitura do frontmatter YAML dos arquivos Markdown da base
// (subconjunto do YAML: escalares, listas inline e listas em bloco)
// Veio da carga manual (biblioteca-legislacao-d1-v2/scripts/lib) em 11/12/2026.
// ============================================================

export function limparValor(v) {
  let s = String(v).trim();
  if (s === '' || s === 'null' || s === '~') return null;
  if ((s.startsWith('"') && s.endsWith('"')) || (s.startsWith("'") && s.endsWith("'"))) {
    s = s.slice(1, -1);
  }
  return s;
}

// ["Pneus inservíveis", "CONAMA 416"] → ['Pneus inservíveis', 'CONAMA 416']
export function parseListaInline(bruto) {
  const interno = bruto.replace(/^\s*\[/, '').replace(/\]\s*$/, '');
  const itens = [];
  let atual = '';
  let aspas = null;

  for (const ch of interno) {
    if (aspas) {
      if (ch === aspas) aspas = null;
      else atual += ch;
    } else if (ch === '"' || ch === "'") {
      aspas = ch;
    } else if (ch === ',') {
      if (atual.trim()) itens.push(atual.trim());
      atual = '';
    } else {
      atual += ch;
    }
  }
  if (atual.trim()) itens.push(atual.trim());

  return itens.filter(Boolean);
}

export function parseYamlSimples(bloco) {
  const dados = {};
  let chaveLista = null;

  for (const linha of bloco.split(/\r?\n/)) {
    if (!linha.trim() || /^\s*#/.test(linha)) continue;

    // item de lista em bloco:  "  - mineracao"
    const item = linha.match(/^\s*-\s+(.*)$/);
    if (item && chaveLista) {
      const v = limparValor(item[1]);
      if (v !== null) dados[chaveLista].push(v);
      continue;
    }

    const m = linha.match(/^([\w-]+)\s*:\s*(.*)$/);
    if (!m) continue;

    const chave = m[1].toLowerCase();
    const bruto = m[2].trim();

    if (bruto === '') {
      dados[chave] = [];
      chaveLista = chave;
    } else if (bruto.startsWith('[')) {
      dados[chave] = parseListaInline(bruto);
      chaveLista = null;
    } else {
      dados[chave] = limparValor(bruto);
      chaveLista = null;
    }
  }

  return dados;
}

export function parseFrontmatter(texto) {
  const t = String(texto).replace(/^\uFEFF/, '');
  const m = t.match(/^---\r?\n([\s\S]*?)\r?\n---\s*(\r?\n|$)/);
  if (!m) return { dados: {}, corpo: t };
  return { dados: parseYamlSimples(m[1]), corpo: t.slice(m[0].length) };
}

// ── tipo (slug) → rótulo do filtro ─────────────────────────
export const ROTULOS_TIPO = {
  'lei': 'Lei',
  'lei-complementar': 'Lei Complementar',
  'lei-delegada': 'Lei Delegada',
  'emenda-constitucional': 'Emenda Constitucional',
  'emenda-constitucional-revisao': 'Emenda Constitucional',
  'decreto': 'Decreto',
  'decreto-lei': 'Decreto-Lei',
  'decreto-legislativo': 'Decreto Legislativo',
  'resolucao': 'Resolução',
  'resolucao-conjunta': 'Resolução Conjunta',
  'instrucao-normativa': 'Instrução Normativa',
  'portaria': 'Portaria',
  'medida-provisoria': 'Medida Provisória',
  'rdc': 'RDC',
  'norma-regulamentadora': 'Norma Regulamentadora',
  'norma-cnen': 'Norma CNEN',
  'constituicao': 'Constituição'
};

function capitalizarSlug(slug) {
  return String(slug)
    .split('-')
    .filter(Boolean)
    .map((p) => p.charAt(0).toUpperCase() + p.slice(1))
    .join(' ');
}

/**
 * O tipo sozinho não distingue "Resolução CEMA" de "Resolução CONAMA":
 * a diferença está no órgão emissor. Por isso o rótulo combina os dois.
 */
export function rotuloTipoNorma(tipo, orgao) {
  const t = String(tipo || '').toLowerCase().trim();
  const o = String(orgao || '').toLowerCase();

  if (t === 'resolucao' || t === 'resolucao-conjunta') {
    if (/\bconama\b/.test(o)) return 'Resolução CONAMA';
    if (/\bcema\b/.test(o)) return 'Resolução CEMA';
  }

  if (t === 'instrucao-normativa') {
    if (/\biat\b/.test(o) || /[áa]gua e terra/.test(o)) return 'IN IAT';
  }

  if (ROTULOS_TIPO[t]) return ROTULOS_TIPO[t];
  return t ? capitalizarSlug(t) : null;
}

export function listaDe(valor) {
  if (valor === null || valor === undefined) return [];
  if (Array.isArray(valor)) return valor.map((v) => String(v).trim()).filter(Boolean);
  return String(valor)
    .split(',')
    .map((v) => v.trim())
    .filter(Boolean);
}

/**
 * Converte o frontmatter em colunas de `legislacoes`.
 * Campo ausente vira null — nunca gera erro.
 */
export function extrairMetadados(fm, arquivo) {
  const situacao = String(fm.situacao || '').toLowerCase().trim() || 'vigente';
  const tags = listaDe(fm.tags).map((t) => String(t).replace(/^#/, '').toLowerCase());

  // A norma é revogada só pela `situacao` (ou `revogada: true`). A tag de controle
  // `revogado` marca dispositivos revogados dentro de uma norma vigente: usar a tag
  // aqui escondia normas vigentes com "Ocultar revogados" (licoes.md, 27/11 e 11/12/2026).
  const revogada =
    /revogad/.test(situacao) ||
    String(fm.revogada).toLowerCase() === 'true';

  const data = fm.data_publicacao || fm.data || fm.data_assinatura || null;
  const ano = parseInt(fm.ano, 10) || (data ? parseInt(String(data).slice(0, 4), 10) : null);

  return {
    slug: fm.arquivo || arquivo,
    nome: fm.norma || fm.titulo || null,
    ementa: fm.ementa || null,
    tipoSlug: fm.tipo || null,
    tipoNorma: rotuloTipoNorma(fm.tipo, fm.orgao),
    esfera: fm.esfera ? String(fm.esfera).toLowerCase().trim() : null,
    uf: fm.uf || null,
    ano: Number.isNaN(ano) ? null : ano,
    orgao: fm.orgao || null,
    // nomes populares (os mesmos do texto verde da lista): contam como título na consulta simples
    apelido: listaDe(fm.nomes_alternativos).join('; ') || fm.apelido || null,
    situacao,
    revogado: revogada ? 1 : 0,
    tags: tags.join(','),
    atividades: listaDe(fm.atividades).join(','),
    dataPublicacao: data
  };
}
