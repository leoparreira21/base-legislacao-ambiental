// Busca vetorizada (em análise): lista de normas aplicáveis a um caso de vistoria ou relatório.
// Separada das outras buscas: usa as mesmas funções de leitura (recebidas em `dep`), mas não altera
// nenhuma delas. Cinco passos:
//   1. o Qwen separa o caso em aspectos (poço, efluente, resíduos...) com as palavras a procurar;
//   2. cada aspecto é buscado por palavra (FTS5) e por sentido (vetores), sem nota mínima;
//   3. triagem: o Qwen lê nome e súmula de todas as achadas e tira as de outro assunto;
//   4. o Qwen julga as que ficaram, com os trechos: A aplica-se, B depende de um fato, C não se aplica;
//   5. uma regra fixa ordena a lista (classe, peso, pontos da coleta). O modelo não decide a ordem.
// Nada do caso é gravado: o D1 guarda só o número de consultas do dia.

export const MODELO_JULGAMENTO = '@cf/qwen/qwen3.8-27b';
export const LIMITE_DIARIO = 30;          // consultas por dia (Leo, 29/12/2026)
export const MAX_JULGADAS = 110;          // teto de normas julgadas; as que passarem dele saem como "não avaliadas"
const POR_LOTE = 12;                      // normas por chamada de julgamento (em paralelo)
const POR_LOTE_TRIAGEM = 40;              // normas por chamada de triagem (em paralelo)
const MAX_ASPECTOS = 24;                  // o modelo às vezes passa do pedido (20); o corte perderia os documentos, que vêm no fim
const MAX_CASO = 6000;                    // caracteres
const POR_LISTA = 20;                     // normas lidas de cada lista de cada aspecto
const RRF_K = 60;
const MAX_TRECHOS = 5;                    // trechos por candidata mostrados ao modelo (3 por sentido, 2 por palavra)
const LETRAS = 'abcde';
const DIRETO_POR_ASPECTO = 2;             // as primeiras de cada aspecto vão ao julgamento sem triagem
// preço do modelo em neurons por token (US$ 0,45 e US$ 3,20 por milhão; US$ 0,011 por mil neurons)
const NEURONS_ENTRADA = 0.45 / 0.011 / 1000;
const NEURONS_SAIDA = 3.2 / 0.011 / 1000;

const cortar = (t, n) => { const s = String(t ?? '').replace(/\s+/g, ' ').trim(); return s.length > n ? s.slice(0, n - 1) + '…' : s; };

// ── Senha e limite do dia ──────────────────────────────────────────────────────────────
export const SQL_TABELA_USO = 'CREATE TABLE IF NOT EXISTS vetorizada_uso (dia TEXT PRIMARY KEY, consultas INTEGER NOT NULL)';
export const diaDeHoje = (agora = new Date()) => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Sao_Paulo' }).format(agora);

export async function consultasDoDia(env, dia = diaDeHoje()) {
  await env.DB.prepare(SQL_TABELA_USO).run();
  return (await env.DB.prepare('SELECT consultas FROM vetorizada_uso WHERE dia = ?').bind(dia).first())?.consultas ?? 0;
}

// Reserva uma consulta antes de gastar IA. Um comando só: duas consultas ao mesmo tempo não passam do limite.
export async function reservarConsulta(env, dia = diaDeHoje()) {
  await env.DB.prepare(SQL_TABELA_USO).run();
  const r = await env.DB.prepare(`INSERT INTO vetorizada_uso (dia, consultas) VALUES (?, 1)
    ON CONFLICT(dia) DO UPDATE SET consultas = consultas + 1 WHERE consultas < ? RETURNING consultas`).bind(dia, LIMITE_DIARIO).first();
  return r?.consultas ?? null; // null: limite atingido
}

// ── Modelo ─────────────────────────────────────────────────────────────────────────────
async function perguntar(env, sistema, usuario, maxTokens, uso) {
  const r = await env.AI.run(MODELO_JULGAMENTO, {
    messages: [{ role: 'system', content: sistema }, { role: 'user', content: usuario }],
    max_tokens: maxTokens, temperature: 0,
    chat_template_kwargs: { enable_thinking: false }, // com raciocínio, a resposta estoura o limite de saída
  });
  uso.entrada += r?.usage?.prompt_tokens ?? 0;
  uso.saida += r?.usage?.completion_tokens ?? 0;
  return String(r?.choices?.[0]?.message?.content ?? r?.response ?? '');
}

// ── 1. Aspectos ────────────────────────────────────────────────────────────────────────
export const SISTEMA_ASPECTOS = `Você ajuda um analista de licenciamento ambiental do Paraná a procurar normas.
Separe o caso em até 20 aspectos que possam ter norma própria. Inclua sempre:
- o licenciamento da atividade e o tipo de licença pedido;
- cada fato observado (água, efluente, resíduo, emissão, ruído, produto químico, vegetação, proximidade de rio etc.), um por linha;
- cada documento ou estudo citado ou pendente (plano, programa, manifesto, inventário, anuência etc.).
Não invente fatos. Não cite números de normas que não estejam no caso.
Responda só com linhas neste formato, sem mais nada:
aspecto | frase de busca, como a norma diria | expressão curta 1 ; expressão curta 2 ; expressão curta 3
As expressões têm de 1 a 3 palavras cada, do jeito que apareceriam no texto da lei.
Exemplo:
Poço próprio | captação de água subterrânea por poço tubular e outorga de direito de uso | poço tubular ; água subterrânea ; outorga captação`;

export function lerAspectos(texto) {
  const vistos = new Set();
  return String(texto).split('\n').map((l) => l.split('|').map((x) => x.trim())).filter((p) => p.length >= 3 && p[0] && p[1])
    .map(([aspecto, frase, expressoes]) => ({
      aspecto: cortar(aspecto.replace(/^[-*\d.\s]+/, ''), 80),
      frase: cortar(frase, 300),
      expressoes: [...new Set(expressoes.split(';').map((x) => cortar(x.replace(/["“”]/g, ''), 60)).filter((x) => /[\p{L}\p{N}]{2}/u.test(x)))].slice(0, 3),
    }))
    .filter((a) => a.aspecto && !vistos.has(a.aspecto.toLowerCase()) && vistos.add(a.aspecto.toLowerCase()))
    .slice(0, MAX_ASPECTOS);
}

// ── 2. Coleta ──────────────────────────────────────────────────────────────────────────
// listas: [{ aspecto, ids: [ids de normas em ordem] }]. Pontos: fusão de rankings recíprocos, em
// que vale a posição da norma em cada lista. Nenhuma norma achada é cortada aqui: no caso real de
// 29/12/2026, um corte nas 60 primeiras perderia 5 das 8 normas esperadas.
export function pontuar(listas) {
  const normas = new Map(), porAspecto = new Map();
  for (const { aspecto, ids } of listas) {
    [...new Set(ids)].forEach((id, i) => {
      if (!normas.has(id)) normas.set(id, { id, pontos: 0, aspectos: new Set() });
      const n = normas.get(id);
      n.pontos += 1 / (RRF_K + i + 1);
      n.aspectos.add(aspecto);
      if (!porAspecto.has(aspecto)) porAspecto.set(aspecto, new Map());
      const a = porAspecto.get(aspecto);
      a.set(id, (a.get(id) ?? 0) + 1 / (RRF_K + i + 1));
    });
  }
  const diretas = new Set([...porAspecto.values()].flatMap((a) => [...a].sort((x, y) => y[1] - x[1] || x[0] - y[0]).slice(0, DIRETO_POR_ASPECTO).map(([id]) => id)));
  return [...normas.values()].map((n) => ({ ...n, aspectos: [...n.aspectos], direta: diretas.has(n.id) })).sort((a, b) => b.pontos - a.pontos || a.id - b.id);
}

// Trechos para as normas achadas só pela súmula: sem trecho, o modelo julga no escuro e descarta
// lei geral aplicável. Pega o melhor dispositivo de cada uma para qualquer das expressões do caso.
async function trechosQueFaltam(env, aspectos, candidatas, dep) {
  const sem = candidatas.filter((c) => !c.trechos.length);
  const consulta = aspectos.flatMap((a) => a.expressoes).map((e) => dep.construirConsultaSimples(e)).filter(Boolean).map((c) => `(${c})`).join(' OR ');
  if (!sem.length || !consulta) return;
  const { results } = await env.DB.prepare(`
    WITH hits AS (
      SELECT d.legislacao_id, d.rotulo, d.texto, d.id_html, dispositivos_fts.rank AS r
      FROM dispositivos_fts JOIN dispositivos d ON d.id = dispositivos_fts.rowid
      WHERE dispositivos_fts MATCH ? AND d.revogado = 0 AND d.id_html IS NOT NULL
        AND d.legislacao_id IN (SELECT value FROM json_each(?))
    ), ord AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY legislacao_id ORDER BY r) AS pos FROM hits)
    SELECT legislacao_id, rotulo AS dispositivo_rotulo, texto AS dispositivo_texto, id_html AS dispositivo_id_html
    FROM ord WHERE pos <= 2 ORDER BY legislacao_id, pos`).bind(consulta, JSON.stringify(sem.map((c) => c.id))).all();
  const porId = new Map(sem.map((c) => [c.id, c]));
  for (const d of results) porId.get(d.legislacao_id)?.trechos.push(d);
}

async function coletar(env, caso, aspectos, filtros, dep) {
  const vetores = await dep.gerarVetores(env, [cortar(caso, 2000), ...aspectos.map((a) => a.frase)]);
  const listas = [];
  const trechos = new Map(); // id da norma → [{ aspecto, d }]
  const guardar = (id, d) => { if (!trechos.has(id)) trechos.set(id, []); trechos.get(id).push(d); };
  const tarefas = [dep.notasDeNormas(env, vetores[0]).then((h) => listas.push({ aspecto: 'caso inteiro', ids: h.slice(0, POR_LISTA).map((x) => x.id) }))];
  aspectos.forEach((a, i) => {
    tarefas.push(dep.notasDeNormas(env, vetores[i + 1]).then((h) => listas.push({ aspecto: a.aspecto, ids: h.slice(0, POR_LISTA).map((x) => x.id) })));
    tarefas.push(dep.notasPorSentido(env, vetores[i + 1], filtros).then((h) => dep.dispositivosPorId(env, h, filtros)).then((ds) => {
      ds.forEach((d) => guardar(d.legislacao_id, d));
      listas.push({ aspecto: a.aspecto, ids: ds.map((d) => d.legislacao_id) });
    }));
    for (const e of a.expressoes) {
      const consulta = dep.construirConsultaSimples(e);
      if (!consulta) continue;
      tarefas.push(dep.buscarPorNorma(env, consulta, filtros, POR_LISTA).then((r) => {
        r.normas.forEach((d) => guardar(d.legislacao_id, d));
        listas.push({ aspecto: a.aspecto, ids: r.normas.map((n) => n.legislacao_id) });
      }));
    }
  });
  // uma lista que falha não derruba a busca, mas é contada e avisada na resposta
  const falhas = (await Promise.allSettled(tarefas)).filter((t) => t.status === 'rejected').length;
  // a ordem de chegada das tarefas varia; a lista final não pode variar com ela
  listas.sort((a, b) => a.aspecto.localeCompare(b.aspecto) || JSON.stringify(a.ids).localeCompare(JSON.stringify(b.ids)));
  // os filtros (vigência, auxiliares) valem antes dos pontos, para norma revogada não ocupar posição
  const normas = new Map((await dep.normasPorId(env, [...new Set(listas.flatMap((l) => l.ids))], filtros)).map((n) => [n.id, n]));
  const candidatas = pontuar(listas.map((l) => ({ ...l, ids: l.ids.filter((id) => normas.has(id)) })));
  return {
    falhas,
    candidatas: candidatas.map((c) => {
      const vistos = new Set();
      const ds = (trechos.get(c.id) ?? []).sort((a, b) => (b.nota ?? 0) - (a.nota ?? 0) || String(a.dispositivo_id_html).localeCompare(String(b.dispositivo_id_html)))
        .filter((d) => d.dispositivo_id_html && !vistos.has(d.dispositivo_id_html) && vistos.add(d.dispositivo_id_html));
      // três por sentido e dois por palavra, quando houver dos dois
      const porSentido = ds.filter((d) => d.nota !== undefined), porPalavra = ds.filter((d) => d.nota === undefined);
      const escolhidos = [...porSentido.slice(0, 3), ...porPalavra.slice(0, 2)];
      for (const d of ds) if (escolhidos.length < MAX_TRECHOS && !escolhidos.includes(d)) escolhidos.push(d);
      return { ...c, norma: normas.get(c.id), trechos: escolhidos };
    }),
  };
}

// ── 3. Triagem por nome e súmula ───────────────────────────────────────────────────────
export const SISTEMA_TRIAGEM = `Você faz a primeira triagem de normas para um analista de licenciamento ambiental do Paraná. Pelo nome e pela súmula, diga quais normas numeradas podem ter alguma regra para o caso.
Fique com: leis e regulamentos gerais (licenciamento, resíduos, água, saneamento, ar, ruído, produtos perigosos, infrações) e normas de assunto presente no caso.
Tire: norma de outra atividade, de outro município ou bacia, de unidade de conservação, de tema ausente do caso, ato interno do órgão (nomeação, câmara técnica, prazo) e norma só de segurança do trabalho.
Na dúvida, fique com a norma.
Responda só com os números que ficam, separados por vírgula. Se nenhuma fica, responda 0.`;

async function triar(env, caso, candidatas, uso) {
  // A triagem oscila de uma rodada para outra: no caso real de 29/12/2026 tirou, numa delas, a
  // Portaria MMA 280/2020, primeira colocada em "PGRS". Por isso as primeiras de cada aspecto não passam por ela.
  const ficam = new Set(candidatas.filter((c) => c.direta).map((c) => c.id));
  await Promise.all(intercalar(candidatas.filter((c) => !c.direta), POR_LOTE_TRIAGEM).map(async (lote) => {
    let numeros = [];
    try {
      const lista = lote.map((c, i) => `${i + 1}. ${c.norma.legislacao_nome}: ${cortar(c.norma.legislacao_ementa, 220)}`).join('\n');
      numeros = ((await perguntar(env, SISTEMA_TRIAGEM, `CASO:\n${caso}\n\nNORMAS:\n${lista}`, 500, uso)).match(/\d+/g) ?? []).map(Number);
    } catch { /* sem resposta, o lote inteiro segue */ }
    // sem resposta utilizável ninguém é tirado: a falha não pode sumir com normas
    lote.forEach((c, i) => { if (!numeros.length || numeros.includes(i + 1)) ficam.add(c.id); });
  }));
  return candidatas.filter((c) => ficam.has(c.id));
}

// ── 4. Julgamento ──────────────────────────────────────────────────────────────────────
export const SISTEMA_JULGAMENTO = `Você faz a triagem de normas para um analista de licenciamento ambiental do Paraná. Ele não pode deixar passar norma aplicável, mas não quer lista cheia de normas sem relação com o caso.
Para cada norma numerada, decida só com o caso e com os trechos dados:
A = aplica-se: um fato do caso aciona a norma, ou ela rege o licenciamento, o documento ou o controle citado.
B = depende: só se aplica se for confirmado um fato que o caso não informa. Diga qual fato.
C = não se aplica: trata de outra atividade, outro município ou bacia, outro tipo de resíduo, ou é ato interno (nomeia servidores, cria câmara técnica, prorroga prazo, delega competência).
Regras:
- Norma de uma atividade específica diferente da do caso é C, mesmo que os trechos se pareçam. A súmula diz para que tipo de empreendimento a norma foi feita: guardar o próprio resíduo, por exemplo, não torna a indústria um empreendimento de armazenamento de resíduos.
- Trecho marcado [EFEITOS SUSPENSOS] não vale como prova.
- Norma que vale só em um município ou área: C se o caso informa outro lugar; B se não informa o lugar.
- Lei geral é A quando um artigo dela regula um fato do caso.
- Os trechos são só uma amostra da norma. Se ela trata de um tema do caso, mas os trechos não bastam para decidir, responda B, não C.
- Todas as normas da lista estão vigentes. Não use conhecimento de fora para afirmar o que a norma exige.
Peso: 1 = sem cumprir, a licença não sai ou fica condicionada; 2 = cria obrigação para o caso; 3 = só complementa.
Responda uma linha por norma, na ordem recebida, sem mais nada:
número|A, B ou C|peso|letra do trecho que comprova, ou -|motivo
O motivo de A diz o fato do caso e o que a norma exige (até 20 palavras). O de B começa com "Confirmar se". O de C tem até 6 palavras.`;

const textoCandidata = (c, n, fichas) => {
  const f = fichas[c.norma.legislacao_slug];
  return [`${n}. ${c.norma.legislacao_nome}: ${cortar(c.norma.legislacao_ementa, 260)}`,
    `   Achada ao procurar: ${cortar(c.aspectos.filter((a) => a !== 'caso inteiro').slice(0, 5).join('; ') || 'o caso inteiro', 200)}`,
    ...(f ? [`   Quando se aplica: ${cortar(f, 420)}`] : []),
    ...c.trechos.map((d, i) => `   ${LETRAS[i]}) ${cortar(d.dispositivo_rotulo, 70)}${/efeitos suspensos/i.test(d.dispositivo_texto) ? ' [EFEITOS SUSPENSOS]' : ''}: ${cortar(d.dispositivo_texto, 260)}`)].join('\n');
};

export function lerJulgamento(texto, quantas) {
  const saida = new Map();
  for (const l of String(texto).split('\n')) {
    const m = /^\s*(\d+)\s*\|\s*([ABC])\s*\|\s*([123])?\s*\|\s*([a-e-])?\)?\s*\|\s*(.*)$/i.exec(l);
    if (!m) continue;
    const n = Number(m[1]);
    if (n < 1 || n > quantas || saida.has(n)) continue;
    saida.set(n, { classe: m[2].toUpperCase(), peso: Number(m[3] || 3), trecho: LETRAS.indexOf((m[4] || '-').toLowerCase()), motivo: cortar(m[5], 300) });
  }
  return saida;
}

// Lotes intercalados: cada chamada recebe candidatas fortes e fracas, para o modelo ter comparação
export function intercalar(lista, porLote = POR_LOTE) {
  const n = Math.max(1, Math.ceil(lista.length / porLote));
  const lotes = Array.from({ length: n }, () => []);
  lista.forEach((x, i) => lotes[i % n].push(x));
  return lotes;
}

async function julgar(env, caso, candidatas, fichas, uso) {
  await Promise.all(intercalar(candidatas).map(async (lote) => {
    const usuario = `CASO:\n${caso}\n\nNORMAS:\n${lote.map((c, i) => textoCandidata(c, i + 1, fichas)).join('\n')}`;
    let r = new Map();
    try { r = lerJulgamento(await perguntar(env, SISTEMA_JULGAMENTO, usuario, 1500, uso), lote.length); } catch { /* o lote fica como não avaliado */ }
    lote.forEach((c, i) => { c.julgamento = r.get(i + 1) ?? null; });
  }));
}

// ── 5. Ordem fixa ──────────────────────────────────────────────────────────────────────
// Não avaliada (resposta incompleta do modelo) vem antes das descartadas, para não sumir da vista.
const ORDEM_CLASSE = { A: 0, B: 1, N: 2, C: 3 };
export function ordenar(normas) {
  return [...normas].sort((a, b) => ORDEM_CLASSE[a.classe] - ORDEM_CLASSE[b.classe] || a.peso - b.peso
    || b.pontos - a.pontos || a.legislacao_slug.localeCompare(b.legislacao_slug));
}

const CONFIG_FICHAS = new WeakMap();
async function lerFichas(env) {
  const chave = env.ASSETS ?? env;
  if (!CONFIG_FICHAS.has(chave)) {
    let f = {};
    try {
      const r = await env.ASSETS?.fetch(new Request('https://biblioteca.local/sentido/fichas.json'));
      if (r?.ok) f = await r.json();
    } catch { /* sem fichas, ficam a súmula e os trechos */ }
    CONFIG_FICHAS.set(chave, f);
  }
  return CONFIG_FICHAS.get(chave);
}

export async function buscarVetorizada(env, caso, filtros, dep) {
  const uso = { entrada: 0, saida: 0 };
  const aspectos = lerAspectos(await perguntar(env, SISTEMA_ASPECTOS, `CASO:\n${caso}`, 1200, uso));
  if (!aspectos.length) throw new Error('aspectos');
  const { candidatas, falhas } = await coletar(env, caso, aspectos, filtros, dep);
  const fichas = await lerFichas(env);
  const ficaram = await triar(env, caso, candidatas, uso);
  const julgadas = ficaram.slice(0, MAX_JULGADAS); // já em ordem de pontos
  await trechosQueFaltam(env, aspectos, julgadas, dep).catch(() => {});
  await julgar(env, caso, julgadas, fichas, uso);
  const naTriagem = new Set(ficaram.map((c) => c.id));
  const normas = ordenar(ficaram.map((c) => {
    const j = c.julgamento;
    const d = c.trechos[j?.trecho ?? -1] ?? null;
    return {
      legislacao_slug: c.norma.legislacao_slug, legislacao_nome: c.norma.legislacao_nome, legislacao_ementa: c.norma.legislacao_ementa,
      classe: j?.classe ?? 'N', peso: j?.peso ?? 3, motivo: j?.motivo ?? '',
      // o dispositivo vem sempre da base: o modelo só escolhe a letra
      dispositivo: d && { rotulo: d.dispositivo_rotulo, id_html: d.dispositivo_id_html, texto: cortar(d.dispositivo_texto, 400) },
      aspectos: c.aspectos.filter((a) => a !== 'caso inteiro'), tem_ficha: !!fichas[c.norma.legislacao_slug], pontos: c.pontos,
    };
  })).map(({ pontos, ...n }) => n);
  return {
    aspectos: aspectos.map((a) => a.aspecto), total: normas.length, normas,
    // tiradas pelo nome e pela súmula: vão só com o nome, para conferência
    fora_da_triagem: candidatas.filter((c) => !naTriagem.has(c.id)).map((c) => ({ legislacao_slug: c.norma.legislacao_slug, legislacao_nome: c.norma.legislacao_nome })),
    nao_avaliadas: normas.filter((n) => n.classe === 'N').length, coletas_com_falha: falhas,
    neurons: Math.round(uso.entrada * NEURONS_ENTRADA + uso.saida * NEURONS_SAIDA),
  };
}

// ── Rota /api/vetorizada ───────────────────────────────────────────────────────────────
// GET: confere a senha e diz quantas consultas foram feitas hoje. POST { caso }: faz a busca.
export async function rotaVetorizada(request, env, dep) {
  const json = (corpo, status = 200) => Response.json(corpo, { status, headers: { 'Cache-Control': 'no-store' } });
  if (request.method !== 'GET' && request.method !== 'POST') return json({ erro: 'Método não aceito.' }, 405);
  if (!env.VETORIZADA_SENHA) return json({ erro: 'A senha da busca vetorizada ainda não foi cadastrada no Cloudflare.' }, 503);
  const ip = request.headers.get('CF-Connecting-IP') ?? 'local';
  if (env.TENTATIVAS_SENHA && !(await env.TENTATIVAS_SENHA.limit({ key: ip })).success) return json({ erro: 'Muitas tentativas. Espere um minuto.' }, 429);
  const senha = /^Bearer\s+(.+)$/i.exec((request.headers.get('Authorization') ?? '').trim())?.[1];
  let informada = null;
  try { informada = senha ? decodeURIComponent(senha) : null; } catch { /* senha malformada */ }
  if (!dep.tokenValido(informada, env.VETORIZADA_SENHA)) return json({ erro: 'Senha incorreta.' }, 401);
  if (request.method === 'GET') return json({ limite: LIMITE_DIARIO, usadas: await consultasDoDia(env) });
  let corpo;
  try { corpo = await request.json(); } catch { return json({ erro: 'Corpo JSON inválido.' }, 400); }
  const caso = String(corpo?.caso ?? '').trim();
  if (caso.length < 15) return json({ erro: 'Descreva o caso com um pouco mais de detalhe.' }, 400);
  if (caso.length > MAX_CASO) return json({ erro: `O caso passa de ${MAX_CASO} caracteres. Resuma ou divida em duas consultas.` }, 400);
  const usadas = await reservarConsulta(env);
  if (usadas === null) return json({ erro: `Limite de ${LIMITE_DIARIO} consultas por dia atingido. Ele recomeça à meia-noite.` }, 429);
  try {
    const filtros = await dep.filtrosDaBusca(env, {}); // só vigentes, sem normas auxiliares
    return json({ limite: LIMITE_DIARIO, usadas, ...(await buscarVetorizada(env, caso, filtros, dep)) });
  } catch (e) {
    console.log(`vetorizada: ${e?.message}`); // só a mensagem de erro, nunca o caso
    return json({ erro: 'A busca vetorizada falhou. Tente de novo; esta tentativa contou no limite do dia.', limite: LIMITE_DIARIO, usadas }, 502);
  }
}
