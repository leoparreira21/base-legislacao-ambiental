// ============================================================
// Comandos SQL da carga e cliente da API REST do D1.
// Cada comando é { sql, params }. Uma norma vira um lote (batch): o D1
// roda o lote como uma transação, então a norma nunca fica pela metade.
// ============================================================

export const SQL_ESTADO = `CREATE TABLE IF NOT EXISTS carga_d1 (
  chave          TEXT PRIMARY KEY,
  valor          TEXT NOT NULL,
  atualizado_em  TEXT NOT NULL DEFAULT (datetime('now'))
)`;

// O D1 limita cada valor a 2 MB e cada comando a 100 KB de SQL; os dispositivos
// vão como JSON num único parâmetro (json_each), em fatias de até ~900 KB.
const LIMITE_JSON = 900_000;
// Teto por requisição; norma maior que isso vai em mais de uma requisição.
const LIMITE_REQUISICAO = 4_000_000;

export function apagarNorma(slug) {
  return [
    { sql: 'DELETE FROM dispositivos WHERE legislacao_id IN (SELECT id FROM legislacoes WHERE slug = ?)', params: [slug] },
    { sql: 'DELETE FROM legislacoes WHERE slug = ?', params: [slug] }
  ];
}

function fatiarDispositivos(dispositivos) {
  const fatias = [];
  let atual = [];
  let tamanho = 2;
  for (const d of dispositivos) {
    const t = Buffer.byteLength(JSON.stringify(d), 'utf8') + 1;
    if (atual.length && tamanho + t > LIMITE_JSON) {
      fatias.push(atual);
      atual = [];
      tamanho = 2;
    }
    atual.push(d);
    tamanho += t;
  }
  if (atual.length) fatias.push(atual);
  return fatias;
}

const SQL_DISPOSITIVOS = `INSERT INTO dispositivos
  (legislacao_id, tipo, rotulo, texto, estrutura, id_html, revogado, ordem)
SELECT (SELECT id FROM legislacoes WHERE slug = ? ORDER BY id DESC LIMIT 1),
       json_extract(value, '$.tipo'), json_extract(value, '$.rotulo'),
       json_extract(value, '$.texto'), json_extract(value, '$.estrutura'),
       json_extract(value, '$.id_html'), json_extract(value, '$.revogado'),
       json_extract(value, '$.ordem')
  FROM json_each(?)`;

/** Comandos que trocam a norma inteira no D1, em uma ou mais requisições. */
export function gravarNorma(leg) {
  const comandos = [
    ...apagarNorma(leg.slug),
    {
      sql: `INSERT INTO legislacoes
        (nome, ementa, slug, arquivo, categoria, data_publicacao, situacao,
         tipo_norma, tipo_slug, esfera, uf, ano, orgao, apelido, revogado, tags, atividades)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      params: [leg.nome, leg.ementa, leg.slug, leg.arquivo, leg.categoria, leg.dataPublicacao,
        leg.situacao, leg.tipoNorma, leg.tipoSlug, leg.esfera, leg.uf, leg.ano,
        leg.orgao, leg.apelido, leg.revogado, leg.tags, leg.atividades]
    }
  ];
  for (const fatia of fatiarDispositivos(leg.dispositivos)) {
    comandos.push({ sql: SQL_DISPOSITIVOS, params: [leg.slug, JSON.stringify(fatia)] });
  }

  const requisicoes = [];
  let atual = [];
  let tamanho = 0;
  for (const c of comandos) {
    const t = c.params.reduce((s, p) => s + (typeof p === 'string' ? p.length * 2 : 16), c.sql.length);
    if (atual.length && tamanho + t > LIMITE_REQUISICAO) {
      requisicoes.push(atual);
      atual = [];
      tamanho = 0;
    }
    atual.push(c);
    tamanho += t;
  }
  if (atual.length) requisicoes.push(atual);
  return requisicoes;
}

/** Cliente da API REST do D1 (POST /query, com `batch`). */
export function clienteRest({ accountId, databaseId, token }) {
  const url = `https://api.cloudflare.com/client/v4/accounts/${accountId}/d1/database/${databaseId}/query`;

  async function enviar(corpo, tentativa = 1) {
    let resp;
    try {
      resp = await fetch(url, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' },
        body: JSON.stringify(corpo)
      });
    } catch (err) {
      if (tentativa < 4) {
        await new Promise((r) => setTimeout(r, 2000 * tentativa));
        return enviar(corpo, tentativa + 1);
      }
      throw err;
    }
    if ((resp.status === 429 || resp.status >= 500) && tentativa < 4) {
      await new Promise((r) => setTimeout(r, 2000 * tentativa));
      return enviar(corpo, tentativa + 1);
    }
    const texto = await resp.text();
    let dados;
    try { dados = JSON.parse(texto); } catch { dados = null; }
    if (!resp.ok || !dados?.success) {
      const erros = dados?.errors ? JSON.stringify(dados.errors) : texto.slice(0, 500);
      const e = new Error(`D1 respondeu HTTP ${resp.status}: ${erros}`);
      e.status = resp.status;
      throw e;
    }
    return dados.result;
  }

  return {
    /** Uma consulta; devolve as linhas. */
    async consultar(sql, params = []) {
      const r = await enviar({ sql, params });
      return r?.[0]?.results ?? [];
    },
    /** Vários comandos numa transação. */
    async lote(comandos) {
      if (comandos.length === 1) return enviar({ sql: comandos[0].sql, params: comandos[0].params });
      return enviar({ batch: comandos.map((c) => ({ sql: c.sql, params: c.params })) });
    }
  };
}
