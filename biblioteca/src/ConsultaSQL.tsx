import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import { Search, X } from 'lucide-react'
import type { ReactNode } from 'react'
import RotuloDispositivo from './RotuloDispositivo'
import Folhinha from './Folhinha'
import CalibrarTermos from './CalibrarTermos'
import BuscaVetorizada from './BuscaVetorizada'
import { buscarDispositivos, carregarFiltros, parametrosBusca } from './consulta'
import { acharMarcas, prepararTermos } from './marcas'
import type { ConsultaPublicada, Filtros, ModoConsulta, ParametrosConsulta, Resultado } from './consulta'

// Faixa da consulta no texto dos dispositivos: usa a API do Worker (D1, busca full-text).
// Só aparece quando a página é servida pelo Worker (há /api); no artefato ou aberta do
// disco ela some sozinha.

// faixa (consulta simples): 1 = termos no título, 2 = na súmula (ou título + súmula), 3 = só no texto
type PorNorma = Resultado & { ocorrencias: number; faixa?: 1 | 2 | 3 }
const ROTULO_FAIXA: Record<number, [string, string]> = {
  1: ['no título', 'Todos os termos estão no título da norma'],
  2: ['na súmula', 'Todos os termos estão na súmula (ou parte no título e o resto na súmula)'],
}
type Sugestao = Resultado & { nota: number; link: string }
// Busca por sentido: uma linha por norma. nota = semelhança com nome + súmula (null: norma
// ainda sem vetor); dispositivos = os dela que passaram da nota mínima (até 3).
type NormaSentido = {
  legislacao_slug: string
  legislacao_nome: string
  legislacao_ementa: string | null
  nota: number | null
  ambito_citado?: string[] // expressões do âmbito da norma citadas na pergunta
  via_termo_geral?: boolean // citada por um termo específico do termo geral digitado (hierarquia.json)
  por_palavra?: { posicao: number | null; ocorrencias: number; na_sumula?: boolean } | null // também achada pela busca por palavra (híbrida)
  total_dispositivos: number
  dispositivos: Sugestao[]
}
// normas: de tema definido (uma linha por norma); gerais: dispositivos de normas gerais
// termos: sugestões de pesquisa (termo geral, irmãos e relacionados), fora do resultado
type RespostaSentido = { normas: NormaSentido[]; gerais: Sugestao[]; termos: string[] }
// "sentido" é só da faixa: o leitor e o localizador continuam com simples/avançada
type ModoFaixa = ModoConsulta | 'sentido'

type Props = {
  esferaDe: (slug: string) => string | undefined // undefined: norma fora da biblioteca
  nomeDe: (slug: string) => string | undefined
  ementaDe: (slug: string) => string | undefined
  ambientalDe: (slug: string) => boolean // leva a folhinha
  publicarConsulta: (consulta: ConsultaPublicada | null) => void
  abrir: (slug: string, ancora: string) => void
  aberto: { arquivo: string; ancora: string }
  fechar?: () => void
  // Área central (sem norma aberta, tela larga): os resultados vão para lá; a caixa de busca fica aqui
  destino?: HTMLElement | null
  aoMudarResultados?: (tem: boolean) => void
}

const TIPOS_DISP: [string, string][] = [
  ['', 'Qualquer dispositivo'],
  ['ementa', 'Ementa'],
  ['caput', 'Caput de artigo'],
  ['paragrafo', 'Parágrafo'],
  ['paragrafo_unico', 'Parágrafo único'],
  ['inciso', 'Inciso'],
  ['alinea', 'Alínea'],
]

// tipo_norma já vem do D1 com o nome de exibição ("IN IAT", "Resolução CEMA")
type Operador = 'OR' | 'AND' | 'NOT' | 'near' | 'aspas' | '*'
const OPERADORES: [Operador, string, string][] = [
  ['OR', 'OR', 'qualquer um dos termos'],
  ['AND', 'AND', 'todos os termos'],
  ['NOT', 'NOT', 'exclui o termo seguinte (não pode iniciar a consulta)'],
  ['near', 'NEAR( , 10)', 'termos a até 10 palavras um do outro'],
  ['aspas', '" "', 'expressão exata'],
  ['*', '*', 'prefixo: resid* acha resíduo, resíduos, residencial…'],
]

const nomeEsfera = (v: string) => (v === 'estadual' ? 'Estadual (PR)' : v.charAt(0).toUpperCase() + v.slice(1))

const AJUDA: Record<ModoFaixa, ReactNode> = {
  simples: <>Digite as palavras, sem se preocupar com acento ou plural. Aparecem os dispositivos com todas
    elas (palavras como “de” e “para” são ignoradas); os que trazem a expressão inteira vêm primeiro.</>,
  avancado: <>Combine com <code>AND</code>, <code>OR</code>, <code>NOT</code> (em maiúsculas), <code>NEAR(a b, 10)</code>{' '}
    para palavras próximas, aspas para expressão exata, <code>*</code> para prefixo (<code>resid*</code>) e parênteses.</>,
  sentido: <>Escreva a pergunta ou o assunto com suas palavras. Aparecem as normas do tema, mesmo sem as mesmas
    palavras (primeiro as que têm o âmbito citado na pergunta, depois pela nota da súmula), com os dispositivos mais
    próximos abaixo; das normas gerais, como as políticas nacionais e estaduais, aparecem só os dispositivos. Só entra
    o que passa de uma nota mínima fixa. Confira sempre o texto.</>,
}

export async function apiDisponivel(): Promise<boolean> {
  if (!location.protocol.startsWith('http')) return false
  try {
    const r = await fetch('/api', { headers: { accept: 'application/json' } })
    if (!r.ok) return false
    const d = await r.json()
    return !!d?.endpoints
  } catch {
    return false
  }
}

// Destaca no trecho os termos que a API usou na consulta (sem acento, início de palavra;
// frases entram inteiras). Sem termos da API, usa as palavras digitadas.
function destacar(texto: string, lista: string[]) {
  const marcas = acharMarcas(texto, prepararTermos(lista))
  if (!marcas.length) return texto
  const partes: ReactNode[] = []
  let pos = 0
  marcas.forEach(([a, b], k) => {
    partes.push(texto.slice(pos, a), <mark key={k} className="brand-highlight rounded-sm">{texto.slice(a, b)}</mark>)
    pos = b
  })
  partes.push(texto.slice(pos))
  return partes
}

export default function ConsultaSQL({ esferaDe, nomeDe, ementaDe, ambientalDe, publicarConsulta, abrir, aberto, fechar, destino = null, aoMudarResultados }: Props) {
  const [q, setQ] = useState('')
  const [modo, setModo] = useState<ModoFaixa>('simples')
  // Busca vetorizada (em análise): tela à parte; as três consultas ficam como estavam
  const [vetorizada, setVetorizada] = useState(false)
  const [temVetorizada, setTemVetorizada] = useState(false)
  const [feita, setFeita] = useState<ParametrosConsulta | null>(null)
  const [termos, setTermos] = useState<string[]>([])
  const [esfera, setEsfera] = useState('')
  const [tipoNorma, setTipoNorma] = useState('')
  const [ano, setAno] = useState('')
  const [tipo, setTipo] = useState('')
  const [vigentes, setVigentes] = useState(true)
  const [opcoes, setOpcoes] = useState<Filtros | null>(null)
  const [res, setRes] = useState<PorNorma[] | null>(null)
  const [sugestoes, setSugestoes] = useState<RespostaSentido | null>(null)
  // Busca por sentido: antes de buscar, os termos do vocabulário que casam com o digitado ("Especifique:")
  const [especificar, setEspecificar] = useState<{ q: string; opcoes: string[] } | null>(null)
  const [erro, setErro] = useState('')
  const [carregando, setCarregando] = useState(false)
  // Calibração de termos: só para Leo. Abrir a biblioteca com ?calibrar=<token das lacunas> guarda o
  // token neste navegador; ?calibrar=sair o apaga.
  const [tokenCalibrar] = useState(() => {
    try {
      const p = new URLSearchParams(window.location.search).get('calibrar')
      if (p === 'sair') { localStorage.removeItem('biblioteca-calibrar'); return '' }
      if (p) { localStorage.setItem('biblioteca-calibrar', p); return p }
      return localStorage.getItem('biblioteca-calibrar') ?? ''
    } catch { return '' }
  })
  const [abertos, setAbertos] = useState<Record<string, Resultado[] | 'carregando'>>({})
  const campo = useRef<HTMLInputElement>(null)
  const requisicao = useRef<AbortController | null>(null)
  const termoConsultado = useRef('')
  const listas = useRef(new Map<string, AbortController>())

  useEffect(() => () => {
    requisicao.current?.abort()
    listas.current.forEach((c) => c.abort())
  }, [])

  useEffect(() => { if (fechar) campo.current?.focus() }, []) // só no painel sobreposto
  useEffect(() => { carregarFiltros().then(setOpcoes) }, [])

  // Botões dos operadores (só no modo avançado): inserem no cursor ou em volta do trecho selecionado.
  const inserirOperador = (op: Operador) => {
    const el = campo.current
    const ini = el?.selectionStart ?? q.length
    const fim = el?.selectionEnd ?? q.length
    const antes = q.slice(0, ini), sel = q.slice(ini, fim), depois = q.slice(fim)
    const sep = (t: string) => (t && !/\s$/.test(t) ? ' ' : '')
    let novo: string, cursorIni: number, cursorFim: number
    if (op === 'aspas' || op === 'near') {
      const [abre, fecha] = op === 'aspas' ? ['"', '"'] : ['NEAR(', ', 10)']
      const pre = antes + sep(antes) + abre
      novo = pre + sel + fecha + (depois && !/^\s/.test(depois) ? ' ' : '') + depois
      cursorIni = pre.length
      cursorFim = pre.length + sel.length
    } else if (op === '*') {
      novo = antes + sel + '*' + depois
      cursorIni = cursorFim = ini + sel.length + 1
    } else {
      const pre = antes.replace(/\s+$/, '') + (antes.trim() ? ' ' : '') + op + ' '
      novo = pre + sel + depois.replace(/^\s+/, '')
      cursorIni = pre.length
      cursorFim = pre.length + sel.length
    }
    cursorPendente.current = [cursorIni, cursorFim]
    setQ(novo)
  }
  // posiciona o cursor logo depois que o campo recebe o texto novo
  const cursorPendente = useRef<[number, number] | null>(null)
  useLayoutEffect(() => {
    const c = cursorPendente.current
    if (!c || !campo.current) return
    cursorPendente.current = null
    campo.current.focus()
    campo.current.setSelectionRange(c[0], c[1])
  }, [q])

  const parametros = (termo: string): ParametrosConsulta => ({ q: termo, modo: modo === 'sentido' ? 'simples' : modo, soVigentes: vigentes, tipo, tipoNorma, esfera, ano })

  // Uma linha por norma (agrupada no D1): o número de dispositivos em que a busca aparece
  // e o dispositivo mais relevante. Os demais só são buscados ao abrir a lista da norma.
  // direto: busca sem o passo "Especifique:" (termo escolhido nele, sugestão de pesquisa ou "como digitado")
  const buscar = async (e?: React.FormEvent, termo = q.trim(), direto = false) => {
    e?.preventDefault()
    requisicao.current?.abort()
    listas.current.forEach((c) => c.abort())
    listas.current.clear()
    publicarConsulta(null)
    if (!termo || (modo !== 'avancado' && !/[\p{L}\p{N}]{2}/u.test(termo))) {
      termoConsultado.current = ''
      setErro('Digite ao menos uma palavra com 2 letras ou mais.')
      setRes(null)
      setSugestoes(null)
      setEspecificar(null)
      setCarregando(false)
      return
    }
    setCarregando(true)
    termoConsultado.current = termo
    setRes(null)
    setSugestoes(null)
    setEspecificar(null)
    setErro('')
    setAbertos({})
    const controle = new AbortController()
    requisicao.current = controle
    try {
      if (modo === 'sentido' && !direto) {
        const r = await fetch('/api/especificar?' + new URLSearchParams({ q: termo }), { signal: controle.signal }).catch(() => null)
        const d = r?.ok ? await r.json().catch(() => null) : null
        if (controle.signal.aborted) return
        if (Array.isArray(d?.opcoes) && d.opcoes.length) {
          setEspecificar({ q: termo, opcoes: d.opcoes as string[] })
          return
        }
      }
      if (modo === 'sentido') {
        // sugestões por sentido: uma linha por norma, com os dispositivos dela; sem destaque de termos nem localizador
        const { modo: _, ...filtros } = parametrosBusca(parametros(termo))
        const r = await fetch('/api/buscar?' + new URLSearchParams({ ...filtros, modo: 'sentido' }), { signal: controle.signal })
        const d = await r.json().catch(() => ({ erro: `Erro ${r.status} no servidor.` }))
        if (!r.ok || d.erro) throw new Error(d.erro || `Erro ${r.status} no servidor.`)
        if (controle.signal.aborted) return
        setSugestoes({ normas: (d.normas ?? []) as NormaSentido[], gerais: (d.dispositivos_gerais ?? []) as Sugestao[], termos: (d.sugestoes_pesquisa ?? []) as string[] })
        setFeita(parametros(termo))
        setTermos([])
        return
      }
      const p = new URLSearchParams({ ...parametrosBusca(parametros(termo)), agrupar: 'norma', limit: '300' })
      const r = await fetch('/api/buscar?' + p, { signal: controle.signal })
      const d = await r.json().catch(() => ({ erro: `Erro ${r.status} no servidor.` }))
      if (!r.ok || d.erro) throw new Error([d.erro || `Erro ${r.status} no servidor.`, d.dica].filter(Boolean).join(' '))
      if (controle.signal.aborted) return
      setRes(d.normas as PorNorma[])
      setFeita(parametros(termo))
      setTermos(Array.isArray(d.termos) && d.termos.length ? d.termos : termo.split(/\s+/))
      publicarConsulta({ parametros: parametros(termo), slugs: d.normas.map((n: PorNorma) => n.legislacao_slug) })
    } catch (err) {
      if (controle.signal.aborted) return
      setErro((err as Error).message)
      setRes(null)
    } finally {
      if (!controle.signal.aborted) setCarregando(false)
    }
  }

  // modo e filtros mudam a contagem: refaz a busca feita
  useEffect(() => {
    if (termoConsultado.current) buscar(undefined, termoConsultado.current)
  }, [modo, tipo, vigentes, tipoNorma, esfera, ano]) // eslint-disable-line react-hooks/exhaustive-deps

  const alternarLista = async (slug: string) => {
    if (abertos[slug]) {
      listas.current.get(slug)?.abort()
      listas.current.delete(slug)
      const { [slug]: _, ...resto } = abertos
      setAbertos(resto)
      return
    }
    setAbertos((a) => ({ ...a, [slug]: 'carregando' }))
    const controle = new AbortController()
    listas.current.set(slug, controle)
    try {
      const { itens } = await buscarDispositivos(feita ?? parametros(q.trim()), slug, controle.signal)
      if (!controle.signal.aborted) setAbertos((a) => ({ ...a, [slug]: itens }))
    } catch {
      if (controle.signal.aborted) return
      setAbertos((a) => { const { [slug]: _, ...resto } = a; return resto })
      setErro('Não foi possível listar os dispositivos dessa norma.')
    } finally {
      if (listas.current.get(slug) === controle) listas.current.delete(slug)
    }
  }

  // normas que não estão na biblioteca (ex.: comentários) ficam de fora
  const visiveis = (res ?? []).filter((r) => esferaDe(r.legislacao_slug) !== undefined)
  const filtrosAtivos = !!(esfera || tipoNorma || ano || tipo || !vigentes)
  const limparFiltros = () => { setEsfera(''); setTipoNorma(''); setAno(''); setTipo(''); setVigentes(true) }
  const totalDispositivos = visiveis.reduce((s, r) => s + r.ocorrencias, 0)

  // da estrutura (Capítulo > Seção > Subseção) mostra o nível mais próximo do dispositivo
  const nivel = (e: string | null) => (e ? e.split(' > ').pop() ?? e : '')

  const ativoEm = (x: Resultado) => aberto.arquivo === x.legislacao_slug && aberto.ancora === (x.dispositivo_id_html ?? '')
  const revogado = (x: Resultado) =>
    x.dispositivo_revogado ? (
      <span className="rounded bg-destructive px-1 text-[10px] font-semibold uppercase text-destructive-foreground">Revogado</span>
    ) : null

  // Lista dos dispositivos de uma norma; textos idênticos (ex.: a alínea "j" dos arts. 19,
  // 34, 42 e 46 da IN IAT 28/2026) aparecem uma vez, com os dispositivos lado a lado.
  const listaDaNorma = (itens: Resultado[]) => {
    const grupos: Resultado[][] = []
    const porTexto = new Map<string, Resultado[]>()
    itens.forEach((r) => {
      const chave = (r.dispositivo_texto ?? r.dispositivo_id_html ?? '').trim()
      const g = porTexto.get(chave)
      if (g) g.push(r)
      else { const n = [r]; porTexto.set(chave, n); grupos.push(n) }
    })
    return (
      <ul className="mt-1.5 space-y-1 border-l-2 pl-2">
        {grupos.map((g) => (
          <li key={g[0].dispositivo_id_html ?? g[0].dispositivo_rotulo}>
            {g.length > 1 && g[0].dispositivo_texto && (
              <p className="px-2 pt-1 text-[12px] leading-snug text-foreground/85">{destacar(g[0].dispositivo_texto, termos)}</p>
            )}
            {g.map((x) => (
              <button
                key={x.dispositivo_id_html ?? x.dispositivo_rotulo}
                onClick={() => abrir(x.legislacao_slug, x.dispositivo_id_html ?? '')}
                className={`block w-full rounded px-2 py-1 text-left transition-colors ${ativoEm(x) ? 'bg-accent' : 'hover:bg-muted'}`}
              >
                <span className="flex flex-wrap items-center gap-1.5 text-xs">
                  <span className="font-medium text-primary"><RotuloDispositivo rotulo={x.dispositivo_rotulo} /></span>
                  {revogado(x)}
                </span>
                {g.length === 1 && x.dispositivo_texto && (
                  <span className="mt-0.5 line-clamp-3 block text-[12px] leading-snug text-foreground/85">{destacar(x.dispositivo_texto, termos)}</span>
                )}
                {x.dispositivo_estrutura && (
                  <span className="block truncate text-[11px] text-muted-foreground" title={x.dispositivo_estrutura}>
                    {nivel(x.dispositivo_estrutura)}
                  </span>
                )}
              </button>
            ))}
          </li>
        ))}
      </ul>
    )
  }

  // Resultados (lista por norma ou sugestões por sentido): na coluna, abaixo da caixa, ou na
  // área central quando a página passa `destino` (sem norma aberta, tela larga).
  const temResultados = vetorizada ? temVetorizada : !!res || !!sugestoes || !!especificar
  useEffect(() => { aoMudarResultados?.(temResultados) }, [temResultados])
  const resultados = (
      <section aria-label="Resultados da consulta" className="min-h-0 flex-1 overflow-y-auto" aria-live="polite">
        {tokenCalibrar && feita && !carregando && !erro && (res || sugestoes) && (
          <CalibrarTermos key={`${modo}|${feita.q}`} pergunta={feita.q} modo={modo} token={tokenCalibrar} />
        )}
        {res && (
          <p className="border-b px-4 py-1.5 text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">
            {visiveis.length} norma{visiveis.length === 1 ? '' : 's'} · {totalDispositivos} dispositivo{totalDispositivos === 1 ? '' : 's'}
          </p>
        )}
        {res && !visiveis.length && !erro && (
          <p className="p-4 text-sm text-muted-foreground">
            Nenhuma norma com “{feita?.q}”{filtrosAtivos ? ' nesses filtros' : ''}.
            {modo === 'avancado' && ' Confira os operadores ou tente a consulta simples.'}
          </p>
        )}
        {especificar && (
          <section aria-label="Especifique" className="m-3 rounded-md border border-primary/50 bg-secondary/40 px-3 py-2">
            <p className="text-sm font-semibold text-primary">Especifique:</p>
            <p className="text-[11px] text-muted-foreground">Termos com relação direta ou de sentido com “{especificar.q}”. Escolha um para buscar.</p>
            <ul className="mt-1.5 flex flex-wrap gap-1.5">
              {especificar.opcoes.map((t) => (
                <li key={t}>
                  <button type="button" onClick={() => { setQ(t); buscar(undefined, t, true) }}
                    className="rounded-full border border-primary/50 px-2.5 py-0.5 text-[12px] text-primary hover:bg-primary/10">
                    {t}
                  </button>
                </li>
              ))}
            </ul>
            <button type="button" onClick={() => buscar(undefined, especificar.q, true)} className="mt-2 text-[11px] text-muted-foreground hover:underline">
              Buscar “{especificar.q}” como digitado
            </button>
          </section>
        )}
        {sugestoes && (() => {
          const normasVis = sugestoes.normas.filter((n) => esferaDe(n.legislacao_slug) !== undefined)
          const geraisVis = sugestoes.gerais.filter((x) => esferaDe(x.legislacao_slug) !== undefined)
          return (
          <section aria-label="Sugestões por sentido" className="m-3 rounded-md border border-dashed border-primary/60 bg-secondary/40">
            <p className="border-b border-dashed border-primary/40 px-3 py-1.5 text-[11px] font-semibold uppercase tracking-wider text-primary">
              Sugestões por sentido · {normasVis.length + geraisVis.length}
            </p>
            <p className="px-3 pt-1.5 text-[11px] leading-snug text-muted-foreground">
              Sugestões por semelhança de sentido, não por palavra: confira o texto antes de usar.
            </p>
            {sugestoes.termos.length > 0 && (
              <div aria-label="Pesquisar também" className="flex flex-wrap items-center gap-1.5 px-3 pt-2">
                <span className="text-[11px] text-muted-foreground">Pesquisar também:</span>
                {sugestoes.termos.map((t) => (
                  <button
                    key={t}
                    type="button"
                    onClick={() => { setQ(t); buscar(undefined, t, true) }}
                    className="rounded-full border border-primary/40 px-2 py-0.5 text-[11px] text-primary hover:bg-primary/10"
                    title="Termo relacionado (termo geral, irmão ou associado): não entra no resultado desta busca"
                  >
                    {t}
                  </button>
                ))}
              </div>
            )}
            {!normasVis.length && !geraisVis.length && (
              <p className="px-3 py-3 text-sm text-muted-foreground">
                Nenhuma sugestão passou da nota mínima{filtrosAtivos ? ' nesses filtros' : ''}. Pode ser uma lacuna da base; tente também a consulta simples.
              </p>
            )}
            {normasVis.length > 0 && geraisVis.length > 0 && (
              <p className="px-3 pt-2 text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">Normas do tema · {normasVis.length}</p>
            )}
            <ul className="divide-y divide-dashed">
              {normasVis.map((n) => {
                const ementa = ementaDe(n.legislacao_slug) ?? n.legislacao_ementa
                return (
                  <li key={n.legislacao_slug} className="py-1">
                    <button
                      onClick={() => abrir(n.legislacao_slug, '')}
                      className={`block w-full px-3 py-1.5 text-left transition-colors ${aberto.arquivo === n.legislacao_slug && !aberto.ancora ? 'bg-accent' : 'hover:bg-muted'}`}
                    >
                      <span className="flex items-start justify-between gap-2">
                        <span className="serif text-[13px] font-semibold leading-snug">{nomeDe(n.legislacao_slug) ?? n.legislacao_nome}{ambientalDe(n.legislacao_slug) && <Folhinha />}</span>
                        {n.nota !== null && (
                          <span className="shrink-0 rounded-full border border-primary/40 px-2 py-0.5 text-[11px] font-semibold tabular-nums text-primary" title="Semelhança de sentido entre a pergunta e o nome + súmula da norma (0 a 1)">
                            nota {n.nota.toFixed(2)}
                          </span>
                        )}
                      </span>
                      {!!n.ambito_citado?.length && (
                        <span className="mt-0.5 inline-block rounded bg-primary/10 px-1.5 text-[10px] font-semibold text-primary" title={n.via_termo_geral ? 'A pergunta cita um termo geral e esta norma trata de um termo específico dele (consultas/hierarquia.json)' : 'A pergunta cita o âmbito desta norma (consultas/ambitos.json)'}>
                          {n.via_termo_geral ? 'termo específico' : 'âmbito'}: {n.ambito_citado.join(', ')}
                        </span>
                      )}
                      {n.por_palavra?.na_sumula && (
                        <span className="ml-1 mt-0.5 inline-block rounded bg-primary/15 px-1.5 text-[10px] font-semibold text-primary" title="Todos os termos digitados estão na súmula: pesa muito mais na ordem">
                          termos na súmula
                        </span>
                      )}
                      {!!n.por_palavra?.ocorrencias && (
                        <span className="ml-1 mt-0.5 inline-block rounded border border-primary/30 px-1.5 text-[10px] text-primary" title="Também achada pela busca por palavra (todos os termos digitados); a ordem junta as duas buscas">
                          palavra: {n.por_palavra.ocorrencias} {n.por_palavra.ocorrencias === 1 ? 'dispositivo' : 'dispositivos'}
                        </span>
                      )}
                      {ementa && <span className="mt-0.5 line-clamp-2 block text-[12px] leading-snug text-muted-foreground">{ementa}</span>}
                    </button>
                    {n.dispositivos.length > 0 && (
                      <ul className="ml-3 border-l border-primary/30">
                        {n.dispositivos.map((x) => (
                          <li key={x.link}>
                            <button
                              onClick={() => abrir(x.legislacao_slug, x.dispositivo_id_html ?? '')}
                              className={`block w-full px-2 py-1 text-left transition-colors ${ativoEm(x) ? 'bg-accent' : 'hover:bg-muted'}`}
                            >
                              <span className="flex flex-wrap items-center gap-1.5 text-xs">
                                <span className="font-medium text-primary"><RotuloDispositivo rotulo={x.dispositivo_rotulo} /></span>
                                <span className="text-[10px] tabular-nums text-muted-foreground" title="Semelhança de sentido entre a pergunta e o dispositivo (0 a 1)">{x.nota.toFixed(2)}</span>
                                {revogado(x)}
                              </span>
                              {x.dispositivo_texto && <span className="mt-0.5 line-clamp-2 block text-[12px] leading-snug text-foreground/85">{x.dispositivo_texto}</span>}
                            </button>
                          </li>
                        ))}
                        {n.total_dispositivos > n.dispositivos.length && (
                          <li className="px-2 py-0.5 text-[11px] text-muted-foreground">
                            e mais {n.total_dispositivos - n.dispositivos.length} dispositivo{n.total_dispositivos - n.dispositivos.length === 1 ? '' : 's'} com sentido parecido
                          </li>
                        )}
                      </ul>
                    )}
                  </li>
                )
              })}
            </ul>
            {geraisVis.length > 0 && (
              <section aria-label="Dispositivos em normas gerais" className="border-t border-dashed border-primary/40">
                <p className="px-3 pt-2 text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">Dispositivos em normas gerais · {geraisVis.length}</p>
                <ul className="divide-y divide-dashed">
                  {geraisVis.map((x) => (
                    <li key={x.link}>
                      <button
                        onClick={() => abrir(x.legislacao_slug, x.dispositivo_id_html ?? '')}
                        className={`block w-full px-3 py-1.5 text-left transition-colors ${ativoEm(x) ? 'bg-accent' : 'hover:bg-muted'}`}
                      >
                        <span className="flex items-start justify-between gap-2">
                          <span className="serif text-[12px] font-semibold leading-snug">{nomeDe(x.legislacao_slug) ?? x.legislacao_nome}{ambientalDe(x.legislacao_slug) && <Folhinha />}</span>
                          <span className="shrink-0 text-[10px] tabular-nums text-muted-foreground" title="Semelhança de sentido entre a pergunta e o dispositivo (0 a 1)">{x.nota.toFixed(2)}</span>
                        </span>
                        <span className="flex flex-wrap items-center gap-1.5 text-xs">
                          <span className="font-medium text-primary"><RotuloDispositivo rotulo={x.dispositivo_rotulo} /></span>
                          {revogado(x)}
                        </span>
                        {x.dispositivo_texto && <span className="mt-0.5 line-clamp-2 block text-[12px] leading-snug text-foreground/85">{x.dispositivo_texto}</span>}
                      </button>
                    </li>
                  ))}
                </ul>
              </section>
            )}
          </section>
          )
        })()}
        <ul>
          {visiveis.map((r) => {
            const lista = abertos[r.legislacao_slug]
            return (
              <li key={r.legislacao_slug} className={`border-b border-l-[3px] ${aberto.arquivo === r.legislacao_slug ? 'border-l-primary' : 'border-l-transparent'}`}>
                <button
                  onClick={() => abrir(r.legislacao_slug, r.dispositivo_id_html ?? '')}
                  className={`block w-full px-4 pb-1.5 pt-2.5 text-left transition-colors ${ativoEm(r) ? 'bg-accent' : 'hover:bg-muted'}`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <span className="serif text-[13px] font-semibold leading-snug">{nomeDe(r.legislacao_slug) ?? r.legislacao_nome}{ambientalDe(r.legislacao_slug) && <Folhinha />}</span>
                    <span className="flex shrink-0 flex-col items-end gap-1">
                      {r.faixa && ROTULO_FAIXA[r.faixa] && (
                        <span className="rounded-full border px-2 py-0.5 text-[11px] font-semibold text-primary" title={ROTULO_FAIXA[r.faixa][1]}>
                          {ROTULO_FAIXA[r.faixa][0]}
                        </span>
                      )}
                      {r.ocorrencias > 0 && (
                        <span
                          className="rounded-full bg-secondary px-2 py-0.5 text-[11px] font-semibold tabular-nums text-secondary-foreground"
                          title="Dispositivos desta norma em que a busca aparece"
                        >
                          {r.ocorrencias} {r.ocorrencias === 1 ? 'ocorrência' : 'ocorrências'}
                        </span>
                      )}
                    </span>
                  </div>
                  <p className="mt-1 text-[13px] leading-snug text-muted-foreground">{ementaDe(r.legislacao_slug) || r.legislacao_ementa || 'Súmula não informada.'}</p>
                </button>
                {r.ocorrencias > 0 && (
                  <div className="px-4 pb-2">
                    <button
                      onClick={() => alternarLista(r.legislacao_slug)}
                      aria-expanded={!!lista}
                      className="text-xs font-medium text-primary underline-offset-2 hover:underline"
                    >
                      {lista === 'carregando' ? 'Carregando…' : lista ? 'Ocultar a lista' : r.ocorrencias === 1 ? 'Ver o dispositivo' : `Ver os ${r.ocorrencias} dispositivos`}
                    </button>
                    {lista && lista !== 'carregando' && listaDaNorma(lista)}
                  </div>
                )}
              </li>
            )
          })}
        </ul>
      </section>
  )

  const sel = 'h-8 rounded-md border bg-card px-2 text-xs text-foreground focus-visible:outline focus-visible:outline-2 focus-visible:outline-ring'

  return (
    <div className="flex h-full min-h-0 flex-col">
      <header className="space-y-2.5 border-b px-4 pb-3 pt-4">
        <div className="flex items-baseline justify-between gap-2">
          <h2 className="serif text-lg font-bold leading-tight">Consulta no texto</h2>
          {fechar && (
            <button onClick={fechar} aria-label="Fechar consulta" className="rounded p-1 text-muted-foreground hover:text-foreground">
              <X className="h-4 w-4" />
            </button>
          )}
        </div>
        <div role="group" aria-label="Tipo de consulta" className="inline-flex rounded-md border bg-card p-0.5 text-xs">
          {(['simples', 'avancado', 'sentido'] as const).map((m) => (
            <button
              key={m}
              type="button"
              aria-pressed={!vetorizada && modo === m}
              onClick={() => { setVetorizada(false); setModo(m) }}
              className={`rounded px-2.5 py-1 font-medium transition-colors ${!vetorizada && modo === m ? 'bg-primary text-primary-foreground' : 'text-muted-foreground hover:text-foreground'}`}
            >
              {m === 'simples' ? 'Simples' : m === 'avancado' ? 'Avançada' : 'Por sentido'}
            </button>
          ))}
        </div>
        <button
          type="button"
          aria-pressed={vetorizada}
          onClick={() => setVetorizada(true)}
          className={`block rounded-md border border-dashed px-2.5 py-1 text-xs font-medium transition-colors ${vetorizada ? 'border-primary bg-primary text-primary-foreground' : 'border-primary/50 text-primary hover:bg-primary/10'}`}
        >
          Busca vetorizada (em análise)
        </button>
        {!vetorizada && <>
        <form noValidate onSubmit={buscar} className="flex gap-1.5" role="search">
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              id="consulta-sql"
              ref={campo}
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder={modo === 'simples' ? 'Ex.: resíduos sólidos' : modo === 'avancado' ? 'Ex.: outorga AND NEAR(captação água, 5)' : 'Ex.: preciso de licença para tirar areia do rio?'}
              aria-label="Texto a buscar nos dispositivos"
              className="h-9 bg-card pl-8 pr-8 text-base md:text-sm"
            />
            {q && <button type="button" aria-label="Limpar consulta no texto" onClick={() => {
              requisicao.current?.abort()
              listas.current.forEach((c) => c.abort())
              listas.current.clear()
              termoConsultado.current = ''
              setQ(''); setFeita(null); setTermos([]); setRes(null); setSugestoes(null); setEspecificar(null); setAbertos({}); setErro(''); setCarregando(false)
              publicarConsulta(null)
              campo.current?.focus()
            }} className="absolute right-2 top-1/2 -translate-y-1/2 rounded p-1 text-muted-foreground hover:text-foreground"><X className="h-4 w-4" /></button>}
          </div>
          <Button type="submit" size="sm" className="h-9" disabled={carregando}>
            {carregando ? 'Buscando…' : 'Buscar'}
          </Button>
        </form>
        {modo === 'avancado' && <div role="toolbar" aria-label="Operadores da consulta avançada" className="flex flex-wrap gap-1">
          {OPERADORES.map(([op, rotulo, dica]) => (
            <button
              key={op}
              type="button"
              title={`${rotulo}: ${dica}`}
              aria-label={`Inserir ${rotulo}: ${dica}`}
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => inserirOperador(op)}
              className="rounded border bg-card px-2 py-0.5 font-mono text-xs font-semibold text-foreground transition-colors hover:border-primary hover:text-primary focus-visible:outline focus-visible:outline-2 focus-visible:outline-ring"
            >
              {rotulo}
            </button>
          ))}
        </div>}
        <div className="grid grid-cols-2 gap-1.5">
          <select aria-label="Tipo de norma" value={tipoNorma} onChange={(e) => setTipoNorma(e.target.value)} className={`${sel} col-span-2`}>
            <option value="">Todos os tipos de norma</option>
            {(opcoes?.tipos ?? []).map((o) => <option key={o.valor} value={o.valor}>{o.valor} ({o.total})</option>)}
          </select>
          <select aria-label="Esfera" value={esfera} onChange={(e) => setEsfera(e.target.value)} className={sel}>
            <option value="">Todas as esferas</option>
            {(opcoes?.esferas.length ? opcoes.esferas : [{ valor: 'federal', total: 0 }, { valor: 'estadual', total: 0 }]).map((o) => (
              <option key={o.valor} value={o.valor}>{nomeEsfera(String(o.valor))}{o.total ? ` (${o.total})` : ''}</option>
            ))}
          </select>
          <select aria-label="Ano" value={ano} onChange={(e) => setAno(e.target.value)} className={sel}>
            <option value="">Qualquer ano</option>
            {(opcoes?.anos ?? []).map((o) => <option key={o.valor} value={o.valor}>{o.valor} ({o.total})</option>)}
          </select>
          <select aria-label="Tipo de dispositivo" value={tipo} onChange={(e) => setTipo(e.target.value)} className={`${sel} col-span-2`}>
            {TIPOS_DISP.map(([v, r]) => <option key={v} value={v}>{r}</option>)}
          </select>
        </div>
        <div className="flex items-center justify-between gap-2">
          <label className="flex items-center gap-1.5 text-xs text-muted-foreground">
            <input type="checkbox" checked={vigentes} onChange={(e) => setVigentes(e.target.checked)} className="accent-[hsl(var(--primary))]" />
            Ocultar revogados
          </label>
          {filtrosAtivos && (
            <button type="button" onClick={limparFiltros} className="text-xs font-medium text-primary underline-offset-2 hover:underline">
              Limpar filtros
            </button>
          )}
        </div>
        <p className="text-[11px] leading-snug text-muted-foreground">{AJUDA[modo]}</p>
        </>}
      </header>

      <BuscaVetorizada ativa={vetorizada} destino={destino} aoMudarResultados={setTemVetorizada}
        esferaDe={esferaDe} nomeDe={nomeDe} ementaDe={ementaDe} ambientalDe={ambientalDe} abrir={abrir} aberto={aberto} />
      {!vetorizada && <>
      {erro && <p className="p-4 text-sm text-destructive">{erro}</p>}
      {!temResultados && !erro && (
        <p className="p-4 text-sm leading-relaxed text-muted-foreground">
          Procura a expressão dentro de artigos, parágrafos, incisos e alíneas de todas as normas. Cada norma aparece uma
          vez, com o número de dispositivos em que a expressão aparece. Clique para abrir a norma no trecho mais relevante.
        </p>
      )}
      {temResultados && destino && (
        <p className="p-4 text-xs leading-relaxed text-muted-foreground">
          Os resultados estão na área central. Ao abrir uma norma, eles passam para esta coluna.
        </p>
      )}
      {destino ? temResultados && createPortal(resultados, destino) : resultados}
      </>}
    </div>
  )
}

