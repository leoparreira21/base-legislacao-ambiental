import { type ReactNode, useEffect, useMemo, useRef, useState } from 'react'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { ArrowLeft, ArrowUp, ChevronDown, ExternalLink, Leaf, Search, TextSearch, X } from 'lucide-react'
import MapaTemas from './MapaTemas'
import ConsultaSQL, { apiDisponivel } from './ConsultaSQL'
import LocalizadorOcorrencias from './LocalizadorOcorrencias'
import type { ConsultaPublicada } from './consulta'
import logo from 'data-url:./assets/amblegis-logo-512.png'
// LazyMotion + domMax carrega tudo junto: o `motion` padrão buscaria o recurso de layout
// num arquivo à parte, que não existe na biblioteca de arquivo único.
import { AnimatePresence, LayoutGroup, LazyMotion, MotionConfig, domMax, m as motion } from 'motion/react'

type Norma = {
  arquivo: string
  norma: string
  tipo: string
  esfera: string
  orgao: string
  ano: number | null
  ementa: string
  situacao: string
  temas?: Record<string, string>
  apelidos: string[]
  nota?: string
  ambiental?: boolean
}

declare global {
  interface Window { CATALOGO_NORMAS?: Norma[]; AUXILIARES_NORMAS?: Norma[] }
}

// Pasta das páginas, relativa a esta página: html/ no site publicado e no artefato;
// ../html quando a biblioteca é aberta de site/ no repositório.
const PASTAS = ['html', '../html']
let PASTA = PASTAS[0]

const TIPOS: [string, string][] = [
  ['constituicao', 'Constituição'],
  ['emenda-constitucional', 'Emendas constitucionais'],
  ['emenda-constitucional-revisao', 'Emendas constitucionais de revisão'],
  ['lei-complementar', 'Leis complementares'],
  ['lei', 'Leis'],
  ['decreto-lei', 'Decretos-leis'],
  ['medida-provisoria', 'Medidas provisórias'],
  ['decreto-legislativo', 'Decretos legislativos'],
  ['decreto', 'Decretos'],
  ['resolucao', 'Resoluções'],
  ['rdc', 'RDCs (Anvisa)'],
  ['instrucao-normativa', 'Instruções normativas'],
  ['portaria', 'Portarias'],
  ['norma-regulamentadora', 'Normas regulamentadoras'],
  ['norma-cnen', 'Normas CNEN'],
  ['resolucao-conjunta', 'Resoluções conjuntas'],
]
const nomeTipo = (t: string) => TIPOS.find(([k]) => k === t)?.[1] ?? t

// Categorias ambientais: reconhecidas pelo início do nome do arquivo (órgão no padrão de nomes
// do README), não pelo campo "orgao", que varia de grafia. Ordem = ordem dos botões e da lista.
const AMBIENTAIS: [string, string, string[]][] = [
  // leis e decretos: pelo campo "ambiental" do catálogo (regra em consultas/normas-ambientais.json)
  ['amb:leis', 'Leis ambientais', []],
  ['amb:decretos', 'Decretos ambientais', []],
  ['amb:conama', 'Resoluções CONAMA', ['resolucao-conama-']],
  ['amb:portaria-ibama', 'Portarias IBAMA', ['portaria-ibama-']],
  ['amb:in-ibama', 'Instruções normativas IBAMA', ['instrucao-normativa-ibama-']],
  ['amb:portaria-mma', 'Portarias MMA', ['portaria-mma-']],
  ['amb:cema', 'Resoluções CEMA', ['resolucao-cema-']],
  ['amb:cerh', 'Resoluções CERH', ['resolucao-cerh-']],
  ['amb:sedest', 'Resoluções SEDEST', ['resolucao-sedest-']],
  ['amb:sema', 'Resoluções SEMA', ['resolucao-sema-']],
  ['amb:portaria-iat', 'Portarias IAT/IAP', ['portaria-iat-', 'portaria-iap-', 'portaria-aguasparana-']],
  ['amb:in-iat', 'Instruções normativas IAT/IAP', ['instrucao-normativa-iat-', 'instrucao-normativa-iap-']],
  ['amb:conjunta', 'Resoluções conjuntas', ['resolucao-conjunta-']],
  // matéria ambiental de outros órgãos ou tipos (CNRH, ANA, Anvisa, MPs...): "incluir" em normas-ambientais.json
  ['amb:outras', 'Outras normas ambientais', []],
]
const DICA_CATEGORIA: Record<string, string> = {
  'amb:leis': 'Leis, leis complementares e decretos-leis de matéria ambiental',
  'amb:decretos': 'Decretos de matéria ambiental',
  'amb:portaria-iat': 'Inclui as portarias do IAP e do AguasParaná, sucedidos pelo IAT',
  'amb:in-iat': 'Inclui as instruções normativas do IAP, antecessor do IAT',
  'amb:sema': 'Secretaria de Estado do Meio Ambiente, antecessora da SEDEST',
  'amb:outras': 'Matéria ambiental em normas de outros órgãos (CNRH, ANA, Anvisa...) e medidas provisórias',
  'amb:cerh': 'Conselho Estadual de Recursos Hídricos',
}
const ehAmbiental = (c: string) => c.startsWith('amb:')
// categoria da norma: a ambiental, se houver; senão o tipo (vai para "Outras normas")
const LEIS = ['lei', 'lei-complementar', 'decreto-lei']
const categoria = (n: { arquivo: string; tipo: string; ambiental?: boolean }) => {
  if (n.ambiental && LEIS.includes(n.tipo)) return 'amb:leis'
  if (n.ambiental && n.tipo === 'decreto') return 'amb:decretos'
  return AMBIENTAIS.find(([, , ps]) => ps.some((p) => n.arquivo.startsWith(p)))?.[0] ?? (n.ambiental ? 'amb:outras' : n.tipo)
}
const nomeCategoria = (c: string) => AMBIENTAIS.find(([k]) => k === c)?.[1] ?? nomeTipo(c)
const ordemCategoria = (c: string) => {
  const a = AMBIENTAIS.findIndex(([k]) => k === c)
  if (a >= 0) return a
  const i = TIPOS.findIndex(([k]) => k === c)
  return 100 + (i < 0 ? 99 : i)
}

// sem acento, minúsculas, "6.938" = "6938"
const normalizar = (s: string) =>
  s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/(\d)\.(?=\d)/g, '$1')

function numero(n: Norma) {
  const m = n.arquivo.match(/-(\d+(?:-\d+)?)-\d{4}$/) || n.arquivo.match(/-(\d+(?:-\d+)?)$/)
  return m ? parseFloat(m[1].replace('-', '.')) : 0
}

// Nomes populares que aparecem em verde: até dois, sem os que só repetem o número do título
// ("LC 140" na Lei Complementar 140/2011 vale só para a busca)
// Sem nome popular, aparece a expressão sobre o âmbito da norma (consultas/notas-verdes.json).
function nomesVisiveis(n: Norma): string[] {
  if (n.nota) return [n.nota]
  const num = n.arquivo.match(/-(\d+)(?:-\d+)?-\d{4}$/)?.[1]
  return n.apelidos.filter((a) => !num || !normalizar(a).split(/[^a-z0-9]+/).includes(num)).slice(0, 2)
}

function lerHash(): { arquivo: string; ancora: string } {
  const h = decodeURIComponent(location.hash.slice(1))
  const [arquivo = '', ancora = ''] = h.split('/')
  return { arquivo, ancora }
}

function carregarScript(pasta: string): Promise<Norma[]> {
  return new Promise((ok, falha) => {
    const s = document.createElement('script')
    s.src = `${pasta}/catalogo.js`
    s.onload = () => (window.CATALOGO_NORMAS ? ok(window.CATALOGO_NORMAS) : falha(new Error('catálogo vazio')))
    s.onerror = () => { s.remove(); falha(new Error('sem catálogo')) }
    document.head.appendChild(s)
  })
}

async function carregarCatalogo(): Promise<Norma[]> {
  for (const p of PASTAS) {
    try {
      const c = await carregarScript(p)
      PASTA = p
      return c
    } catch { /* tenta a próxima pasta */ }
  }
  throw new Error('não encontrei html/catalogo.js')
}

const seletor = 'h-8 w-full rounded-md border bg-card px-2 text-xs text-foreground focus-visible:outline focus-visible:outline-2 focus-visible:outline-ring'

// Movimento dos botões de categoria (Motion): surgem crescendo, somem encolhendo,
// e os vizinhos deslizam para o lugar (layout). Com "reduzir movimento" no sistema, só esmaecem.
const MOLA = { type: 'spring', stiffness: 520, damping: 38, mass: 0.7 } as const
const SURGIR = {
  layout: true,
  initial: { opacity: 0, scale: 0.6, filter: 'blur(4px)' },
  animate: { opacity: 1, scale: 1, filter: 'blur(0px)' },
  exit: { opacity: 0, scale: 0.6, filter: 'blur(4px)', transition: { duration: 0.16, ease: 'easeIn' } },
  transition: MOLA,
} as const

// número que rola quando muda (troca de esfera ou situação)
// Anima a altura real do bloco dos filtros (não só a aparência), para a lista de normas
// abaixo deslizar junto quando botões somem ou aparecem.
function AlturaAnimada({ children }: { children: ReactNode }) {
  const dentro = useRef<HTMLDivElement>(null)
  const [altura, setAltura] = useState<number | 'auto'>('auto')
  useEffect(() => {
    const el = dentro.current
    if (!el) return
    const ro = new ResizeObserver(() => setAltura(el.offsetHeight))
    ro.observe(el)
    return () => ro.disconnect()
  }, [])
  return (
    <motion.div initial={false} animate={{ height: altura }} transition={{ type: 'spring', stiffness: 380, damping: 40 }} className="-mx-1 overflow-hidden">
      <div ref={dentro} className="px-1 py-px">{children}</div>
    </motion.div>
  )
}

function Contagem({ valor }: { valor: number }) {
  return (
    <span className="relative inline-flex overflow-hidden align-bottom tabular-nums opacity-70">
      <AnimatePresence mode="popLayout" initial={false}>
        <motion.span key={valor} initial={{ y: '-100%', opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: '100%', opacity: 0 }} transition={{ duration: 0.22 }}>
          {valor}
        </motion.span>
      </AnimatePresence>
    </span>
  )
}

function BotaoCategoria({ rotulo, dica, contagem, ativo, destaque, alternar, indice = 0 }: {
  rotulo: string; dica?: string; contagem: number; ativo: boolean; destaque?: boolean; alternar: () => void; indice?: number
}) {
  const base = destaque ? 'bg-card' : ''
  return (
    <motion.button
      {...SURGIR}
      transition={{ ...MOLA, delay: Math.min(indice, 12) * 0.018 }}
      whileTap={{ scale: 0.94 }}
      aria-pressed={ativo}
      title={dica}
      onClick={alternar}
      className={`rounded-full border px-2.5 py-0.5 text-xs transition-colors ${
        ativo
          ? destaque ? 'border-primary bg-primary font-semibold text-primary-foreground' : 'border-primary bg-accent font-semibold text-accent-foreground'
          : `${base} text-muted-foreground hover:border-primary hover:text-foreground`
      }`}
    >
      {rotulo} <Contagem valor={contagem} />
    </motion.button>
  )
}

export default function App() {
  const [normas, setNormas] = useState<Norma[] | null>(null)
  const [erro, setErro] = useState('')
  const [q, setQ] = useState('')
  const [esfera, setEsfera] = useState<'todas' | 'federal' | 'estadual'>('todas')
  const [situacao, setSituacao] = useState<'todas' | 'vigente' | 'revogada'>('todas')
  const [tipos, setTipos] = useState<string[]>([])
  const [outrasAbertas, setOutrasAbertas] = useState(false)
  const [sel, setSel] = useState(lerHash)
  // endereço pedido ao leitor; muda só por escolha na lista ou no endereço da página,
  // não quando o leitor segue um link interno (senão recarregaria o documento)
  const [pedido, setPedido] = useState(lerHash)
  const [recarga, setRecarga] = useState(0)
  const busca = useRef<HTMLInputElement>(null)
  const quadro = useRef<HTMLIFrameElement>(null)
  const [documento, setDocumento] = useState<Document | null>(null)
  const [consulta, setConsulta] = useState<ConsultaPublicada | null>(null)
  const [trilha, setTrilha] = useState<{ tema: string; origem?: { arquivo: string; ancora: string } } | null>(null)
  const [localizar, setLocalizar] = useState(false)
  const botaoLocalizador = useRef<HTMLButtonElement>(null)
  const fecharLocalizador = () => {
    setLocalizar(false)
    requestAnimationFrame(() => botaoLocalizador.current?.focus())
  }

  useEffect(() => {
    carregarCatalogo().then(setNormas).catch((e) => setErro(e.message))
    const h = () => { setTrilha(null); setSel(lerHash()); setPedido(lerHash()); setRecarga((r) => r + 1) }
    window.addEventListener('hashchange', h)
    const tecla = (e: KeyboardEvent) => {
      if (e.key === '/' && document.activeElement?.tagName !== 'INPUT') {
        e.preventDefault()
        busca.current?.focus()
      }
    }
    window.addEventListener('keydown', tecla)
    return () => {
      window.removeEventListener('hashchange', h)
      window.removeEventListener('keydown', tecla)
    }
  }, [])

  const [api, setApi] = useState(false)
  const [painel, setPainel] = useState(false) // consulta no texto em telas menores que xl
  useEffect(() => { apiDisponivel().then(setApi) }, [])

  const navegar = (arquivo: string, ancora = '') => {
    const novo = arquivo ? `#${arquivo}${ancora ? '/' + ancora : ''}` : ' '
    history.pushState(null, '', novo === ' ' ? location.pathname + location.search : novo)
    // mesma norma já aberta no leitor: só leva ao dispositivo, sem recarregar
    const win = quadro.current?.contentWindow
    if (arquivo && ancora && arquivo === sel.arquivo && arquivo === pedido.arquivo && win) {
      try {
        win.location.hash = ancora
        setSel({ arquivo, ancora })
        return
      } catch { /* recarrega abaixo */ }
    }
    setSel({ arquivo, ancora })
    setDocumento(null)
    setPedido({ arquivo, ancora })
    setRecarga((r) => r + 1)
  }

  const abrir = (arquivo: string, ancora = '') => {
    setTrilha(null)
    navegar(arquivo, ancora)
  }

  const abrirPeloTema = (arquivo: string, ancora: string, tema: string, ancoraOrigem: string) => {
    setTrilha({ tema, origem: { arquivo: sel.arquivo, ancora: ancoraOrigem || sel.ancora } })
    setLocalizar(true)
    navegar(arquivo, ancora)
  }

  // No celular a lista inteira rola (cabeçalho com busca e filtros incluso); depois de
  // passar do cabeçalho aparece o botão de voltar ao topo.
  const lista = useRef<HTMLElement>(null)
  const [topo, setTopo] = useState(false)
  const aoRolarLista = () => {
    const el = lista.current
    if (el) setTopo(el.scrollTop > 240 && !window.matchMedia('(min-width: 768px)').matches)
  }

  const abrirDaConsulta = (arquivo: string, ancora: string) => {
    setLocalizar(true)
    abrir(arquivo, ancora)
    if (!window.matchMedia('(min-width: 1280px)').matches) setPainel(false)
  }

  const presentesTipos = useMemo(() => {
    const c = new Map<string, number>()
    // conta só as normas da esfera e da situação escolhidas: categoria sem norma não vira botão
    normas?.forEach((n) => {
      if (esfera !== 'todas' && n.esfera !== esfera) return
      if (situacao !== 'todas' && n.situacao !== situacao) return
      const k = categoria(n)
      c.set(k, (c.get(k) ?? 0) + 1)
    })
    return [...c.entries()].sort((a, b) => ordemCategoria(a[0]) - ordemCategoria(b[0]))
  }, [normas, esfera, situacao])
  // categoria marcada cujo botão sumiu (troca de esfera ou situação) deixa de filtrar
  useEffect(() => {
    if (!normas) return
    const visiveis = new Set(presentesTipos.map(([t]) => t))
    if (tipos.some((t) => !visiveis.has(t))) setTipos(tipos.filter((t) => visiveis.has(t)))
  }, [presentesTipos]) // eslint-disable-line react-hooks/exhaustive-deps
  const outrasTotal = presentesTipos.filter(([t]) => !ehAmbiental(t)).reduce((s, [, c]) => s + c, 0)
  useEffect(() => { if (normas && !outrasTotal) setOutrasAbertas(false) }, [normas, outrasTotal])

  const filtradas = useMemo(() => {
    if (!normas) return []
    const termos = normalizar(q).split(/\s+/).filter(Boolean)
    return normas.filter((n) => {
      if (esfera !== 'todas' && n.esfera !== esfera) return false
      if (situacao !== 'todas' && n.situacao !== situacao) return false
      if (tipos.length && !tipos.includes(categoria(n))) return false
      if (!termos.length) return true
      const alvo = normalizar([n.norma, n.arquivo, n.ementa, n.orgao, n.nota ?? '', ...n.apelidos].join(' '))
      return termos.every((t) => alvo.includes(t))
    })
  }, [normas, q, esfera, situacao, tipos])

  const grupos = useMemo(() => {
    const g = new Map<string, Norma[]>()
    filtradas.forEach((n) => { const k = categoria(n); g.set(k, [...(g.get(k) ?? []), n]) })
    return [...g.entries()]
      .sort((a, b) => ordemCategoria(a[0]) - ordemCategoria(b[0]))
      .map(([t, ns]) => [t, ns.sort((a, b) => (b.ano ?? 0) - (a.ano ?? 0) || numero(b) - numero(a))] as const)
  }, [filtradas])

  // Normas auxiliares (só alteram ou revogam outras): fora da lista e das buscas, mas abrem no
  // leitor pelo link da diretora ou pelo endereço.
  const auxiliar = normas ? window.AUXILIARES_NORMAS?.find((n) => n.arquivo === sel.arquivo) : undefined
  const atual = normas?.find((n) => n.arquivo === sel.arquivo) ?? auxiliar
  // A caixa da consulta no texto fica sempre na coluna da direita. Em tela larga (xl) e sem
  // norma aberta, os resultados dela vão para a área central (portal em `destino`); ao abrir
  // uma norma, voltam para a coluna, abaixo da caixa; ao fechar, voltam ao centro.
  const [largo, setLargo] = useState(() => window.matchMedia('(min-width: 1280px)').matches)
  useEffect(() => {
    const m = window.matchMedia('(min-width: 1280px)')
    const f = () => setLargo(m.matches)
    m.addEventListener('change', f)
    return () => m.removeEventListener('change', f)
  }, [])
  const [destino, setDestino] = useState<HTMLElement | null>(null)
  const [temResultados, setTemResultados] = useState(false)
  const resultadosNoCentro = api && !!normas && largo && !atual
  const parametrosLeitor = trilha ? { q: trilha.tema, tipo: '', soVigentes: false }
    : atual && consulta?.slugs.includes(atual.arquivo) ? consulta.parametros : null
  const filtrosAtivos = q || esfera !== 'todas' || situacao !== 'todas' || tipos.length

  // O documento entra no leitor como srcdoc (texto baixado + <base>): funciona também onde a
  // página não pode embutir outros endereços (artefato). Sem fetch (aberto do disco, file://),
  // o leitor carrega o arquivo direto pelo src.
  const [doc, setDoc] = useState<{ n: number; html: string | null } | null>(null)
  useEffect(() => {
    if (!pedido.arquivo || !normas) return
    let vivo = true
    const n = recarga
    fetch(`${PASTA}/${pedido.arquivo}.html`)
      .then((r) => (r.ok ? r.text() : Promise.reject(new Error(String(r.status)))))
      .then((t) => {
        const base = new URL(`${PASTA}/`, location.href).href
        if (vivo) setDoc({ n, html: t.replace(/<head>/i, `<head><base href="${base}">`) })
      })
      .catch(() => vivo && setDoc({ n, html: null }))
    return () => { vivo = false }
  }, [pedido.arquivo, recarga, normas])

  // mantém a norma aberta visível na lista (endereço direto, links entre normas)
  useEffect(() => {
    document.querySelector('nav a[aria-current="page"]')?.scrollIntoView({ block: 'nearest' })
  }, [sel.arquivo, normas])

  const ehNorma = (arq: string) => [normas, window.AUXILIARES_NORMAS].some((l) => l?.some((n) => n.arquivo === arq))

  // Liga o documento à biblioteca: esconde "Todas as normas" (a lista é esta), leva à âncora
  // pedida e abre na biblioteca os links para outras normas.
  const aoCarregar = () => {
    try {
      const win = quadro.current?.contentWindow
      const d = quadro.current?.contentDocument
      if (!win || !d) return
      setDocumento(d)
      d.querySelectorAll<HTMLAnchorElement>('.barra a[href$="index.html"]').forEach((a) => (a.style.display = 'none'))
      if (doc?.html) {
        if (pedido.ancora) win.location.hash = pedido.ancora
        d.addEventListener('click', (ev) => {
          const a = (ev.target as Element).closest?.('a[href]') as HTMLAnchorElement | null
          if (!a || ev.defaultPrevented) return
          const href = a.getAttribute('href') || ''
          if (href.startsWith('#')) {
            ev.preventDefault()
            win.location.hash = href.slice(1)
            return
          }
          const u = new URL(a.href)
          const arq = decodeURIComponent(u.pathname.split('/').pop() || '').replace(/\.html$/, '')
          if (u.origin === location.origin && u.pathname.endsWith('.html')) {
            ev.preventDefault()
            if (ehNorma(arq)) abrir(arq, decodeURIComponent(u.hash.slice(1)))
          } else {
            a.target = '_blank'
            a.rel = 'noopener'
          }
        })
      } else {
        const arq = decodeURIComponent(win.location.pathname.split('/').pop() || '').replace(/\.html$/, '')
        if (arq && arq !== sel.arquivo && ehNorma(arq)) {
          history.replaceState(null, '', `#${arq}`)
          setSel({ arquivo: arq, ancora: '' })
        }
      }
    } catch {
      /* origem diferente (ex.: file://): sem sincronização, o documento funciona igual */
    }
  }

  const pronto = doc && doc.n === recarga
  const src = pedido.arquivo ? `${PASTA}/${pedido.arquivo}.html${pedido.ancora ? '#' + pedido.ancora : ''}` : ''

  return (
    <div className="flex h-full flex-col md:flex-row">
      {/* Lista */}
      <aside
        ref={lista}
        onScroll={aoRolarLista}
        className={`${atual ? 'hidden md:flex' : 'flex'} min-h-0 flex-1 flex-col overflow-y-auto border-r md:w-[400px] md:flex-none md:overflow-hidden lg:w-[440px]`}
      >
        <header className="brand-header space-y-2 border-b px-4 pb-3 pt-2">
          <div className="brand-identity">
            <img className="brand-logo" src={logo} width="64" height="64" alt="AmbLegis Database — Legislação Ambiental · Paraná" />
            <div className="min-w-0 flex-1 space-y-1">
              <h1 className="serif text-xl font-bold leading-tight">Biblioteca de normas</h1>
              <div className="flex flex-wrap items-baseline justify-between gap-x-2 gap-y-1 text-xs text-muted-foreground">
                <span>AmbLegis Database</span>
                <span className="tabular-nums">{normas ? `${filtradas.length} de ${normas.length}` : ''}</span>
              </div>
            </div>
          </div>
          {api && (
            <Button variant="outline" size="sm" className="w-full justify-start xl:hidden" onClick={() => setPainel(true)}>
              <TextSearch className="h-4 w-4" /> Consulta no texto dos dispositivos
            </Button>
          )}
          <div className="relative">
            <Search className="pointer-events-none absolute left-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              ref={busca}
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Número, nome ou assunto"
              aria-label="Buscar normas"
              className="h-10 bg-card pl-8 pr-8 text-base md:text-sm"
            />
            {q && (
              <button
                aria-label="Limpar busca"
                onClick={() => setQ('')}
                className="absolute right-2 top-1/2 -translate-y-1/2 rounded p-1 text-muted-foreground hover:text-foreground"
              >
                <X className="h-4 w-4" />
              </button>
            )}
          </div>
          <div className="grid grid-cols-2 gap-1.5">
            <select aria-label="Esfera" value={esfera} onChange={(e) => setEsfera(e.target.value as typeof esfera)} className={seletor}>
              <option value="todas">Todas as esferas</option>
              <option value="federal">Federal</option>
              <option value="estadual">Estadual (PR)</option>
            </select>
            <select aria-label="Situação" value={situacao} onChange={(e) => setSituacao(e.target.value as typeof situacao)} className={seletor}>
              <option value="todas">Vigentes e revogadas</option>
              <option value="vigente">Vigentes</option>
              <option value="revogada">Revogadas</option>
            </select>
          </div>
          <LazyMotion features={domMax} strict>
          <MotionConfig reducedMotion="user">
          <LayoutGroup>
          <AlturaAnimada>
          <div className="space-y-1.5">
            <motion.div layout role="group" aria-labelledby="rotulo-ambiental" className="rounded-lg border border-primary/20 bg-accent/80 p-2" transition={MOLA}>
              <motion.p layout="position" id="rotulo-ambiental" className="mb-1.5 flex items-center gap-1 text-[11px] font-semibold uppercase tracking-wider text-primary dark:text-accent-foreground">
                <Leaf className="h-3.5 w-3.5" aria-hidden /> Legislação ambiental
              </motion.p>
              <div className="relative flex flex-wrap gap-1.5">
                <AnimatePresence initial={false}>
                  {presentesTipos.filter(([t]) => ehAmbiental(t)).map(([t, c]) => (
                    <BotaoCategoria key={t} rotulo={nomeCategoria(t)} dica={DICA_CATEGORIA[t]} contagem={c} ativo={tipos.includes(t)} destaque
                      alternar={() => setTipos(tipos.includes(t) ? tipos.filter((x) => x !== t) : [...tipos, t])} />
                  ))}
                </AnimatePresence>
              </div>
            </motion.div>
            <motion.div layout="position" className="relative flex flex-wrap items-center gap-1.5" transition={MOLA}>
              <AnimatePresence mode="popLayout" initial={false}>
                {outrasTotal > 0 && (
                  <motion.button
                    key="outras"
                    {...SURGIR}
                    aria-expanded={outrasAbertas}
                    aria-controls="outras-normas"
                    onClick={() => {
                      // ao recolher, desfaz a seleção que ficaria escondida
                      if (outrasAbertas) setTipos(tipos.filter(ehAmbiental))
                      setOutrasAbertas(!outrasAbertas)
                    }}
                    className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs transition-colors ${
                      outrasAbertas ? 'border-foreground/40 bg-secondary font-semibold text-foreground' : 'text-muted-foreground hover:border-primary hover:text-foreground'
                    }`}
                  >
                    Outras normas{' '}
                    <Contagem valor={outrasTotal} />
                    <ChevronDown className={`h-3 w-3 transition-transform ${outrasAbertas ? 'rotate-180' : ''}`} aria-hidden />
                  </motion.button>
                )}
                {filtrosAtivos ? (
                  <motion.button
                    key="limpar"
                    {...SURGIR}
                    onClick={() => { setQ(''); setEsfera('todas'); setSituacao('todas'); setTipos([]); setOutrasAbertas(false) }}
                    className="px-1 text-xs text-primary underline-offset-2 hover:underline"
                  >
                    Limpar filtros
                  </motion.button>
                ) : null}
              </AnimatePresence>
            </motion.div>
            <AnimatePresence initial={false}>
              {outrasAbertas && (
                <motion.div
                  key="painel-outras"
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: 'auto', opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  transition={{ duration: 0.28, ease: [0.22, 1, 0.36, 1] }}
                  className="overflow-hidden"
                >
                  <motion.div layout id="outras-normas" role="group" aria-label="Outras normas" className="relative flex flex-wrap gap-1.5 rounded-lg border bg-secondary/50 p-2" transition={MOLA}>
                    <AnimatePresence initial={false}>
                      {presentesTipos.filter(([t]) => !ehAmbiental(t)).map(([t, c], k) => (
                        <BotaoCategoria key={t} indice={k} rotulo={nomeCategoria(t)} contagem={c} ativo={tipos.includes(t)}
                          alternar={() => setTipos(tipos.includes(t) ? tipos.filter((x) => x !== t) : [...tipos, t])} />
                      ))}
                    </AnimatePresence>
                  </motion.div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
          </AlturaAnimada>
          </LayoutGroup>
          </MotionConfig>
          </LazyMotion>
        </header>

        <nav className="md:min-h-0 md:flex-1 md:overflow-y-auto" aria-label="Normas">
          {erro && (
            <p className="p-4 text-sm text-destructive">
              Não foi possível carregar o catálogo ({erro}). Rode <code>python scripts/gerar_html.py</code>.
            </p>
          )}
          {!normas && !erro && <p className="p-4 text-sm text-muted-foreground">Carregando…</p>}
          {normas && !filtradas.length && (
            <p className="p-4 text-sm text-muted-foreground">Nenhuma norma corresponde à busca e aos filtros.</p>
          )}
          {grupos.map(([t, ns]) => (
            <section key={t}>
              <h2 className="sticky top-0 z-10 border-b bg-background/95 px-4 py-1.5 text-[11px] font-semibold uppercase tracking-wider text-muted-foreground backdrop-blur">
                {nomeCategoria(t)} · {ns.length}
              </h2>
              <ul>
                {ns.map((n) => {
                  const ativo = n.arquivo === sel.arquivo
                  return (
                    <li key={n.arquivo}>
                      <a
                        href={`#${n.arquivo}`}
                        onClick={(e) => { e.preventDefault(); abrir(n.arquivo) }}
                        aria-current={ativo ? 'page' : undefined}
                        className={`block border-b border-l-[3px] px-4 py-2.5 transition-colors ${
                          ativo ? 'border-l-primary bg-accent' : 'border-l-transparent hover:bg-muted'
                        }`}
                      >
                        <div className="flex items-start justify-between gap-2">
                          <span className={`serif text-[15px] font-semibold leading-snug ${ativo ? 'text-accent-foreground' : ''}`}>
                            {n.norma}
                          </span>
                          {n.situacao === 'revogada' && (
                            <Badge variant="destructive" className="shrink-0 px-1.5 py-0 text-[10px] uppercase">Revogada</Badge>
                          )}
                        </div>
                        {nomesVisiveis(n).length > 0 && (
                          <div className="mt-0.5 text-xs font-medium text-primary">{nomesVisiveis(n).join(' · ')}</div>
                        )}
                        <p className="mt-0.5 line-clamp-2 text-[13px] leading-snug text-muted-foreground">{n.ementa}</p>
                      </a>
                    </li>
                  )
                })}
              </ul>
            </section>
          ))}
        </nav>
      </aside>

      {topo && !atual && (
        <button
          onClick={() => lista.current?.scrollTo({ top: 0, behavior: 'smooth' })}
          aria-label="Voltar ao topo"
          className="fixed right-3 z-20 flex h-9 w-9 items-center justify-center rounded-full border bg-card text-primary shadow-md md:hidden"
          style={{ top: 'calc(env(safe-area-inset-top, 0px) + 12px)' }}
        >
          <ArrowUp className="h-4 w-4" />
        </button>
      )}

      {/* Leitor */}
      <main className={`${atual ? 'flex' : 'hidden md:flex'} min-h-0 min-w-0 flex-1 flex-col`}>
        {atual ? (
          <>
            <div className="flex items-center gap-2 border-b bg-card px-2 py-2 md:px-4">
              <Button variant="ghost" size="sm" className="md:hidden" onClick={() => abrir('')} aria-label="Voltar à lista">
                <ArrowLeft className="h-4 w-4" /> Lista
              </Button>
              <div className="min-w-0 flex-1">
                <div className="serif truncate text-sm font-semibold">{atual.norma}</div>
                <div className="truncate text-xs text-muted-foreground">
                  {auxiliar ? 'Norma auxiliar · ' : ''}{atual.orgao || nomeTipo(atual.tipo)}{atual.situacao === 'revogada' ? ' · revogada' : ''}
                </div>
              </div>
              {!auxiliar && <MapaTemas key={atual.arquivo} inicial={atual} normas={normas!} abrir={abrirPeloTema} />}
              <Button asChild variant="outline" size="sm">
                <a href={`${PASTA}/${atual.arquivo}.html`} target="_blank" rel="noopener">
                  <ExternalLink className="h-4 w-4" /> <span className="hidden sm:inline">Nova aba</span>
                </a>
              </Button>
              <Button variant="ghost" size="sm" className="hidden md:inline-flex" onClick={() => abrir('')} aria-label="Fechar documento">
                <X className="h-4 w-4" />
              </Button>
            </div>
            {trilha?.origem && <div className="border-b px-3 py-1">
              <Button variant="ghost" size="sm" onClick={() => {
                const origem = trilha.origem!
                setTrilha({ tema: trilha.tema })
                setLocalizar(true)
                navegar(origem.arquivo, origem.ancora)
              }}><ArrowLeft size={16}/> Voltar à norma anterior</Button>
            </div>}
            {parametrosLeitor && (
              localizar ? (
                <LocalizadorOcorrencias
                  parametros={parametrosLeitor}
                  buscaNoTexto={!!trilha}
                  slug={atual.arquivo}
                  ancora={sel.ancora}
                  documento={pronto ? documento : null}
                  ir={(id) => navegar(atual.arquivo, id)}
                  fechar={fecharLocalizador}
                />
              ) : (
                <div className="border-b px-3 py-1.5">
                  <Button ref={botaoLocalizador} variant="outline" size="sm" onClick={() => setLocalizar(true)}>
                    <TextSearch className="h-4 w-4" /> Localizar ocorrências
                  </Button>
                </div>
              )
            )}
            {pronto ? (
            <iframe
              key={recarga}
              ref={quadro}
              {...(doc.html ? { srcDoc: doc.html } : { src })}
              title={atual.norma}
              onLoad={aoCarregar}
              className="min-h-0 w-full flex-1 border-0 bg-background"
            />
            ) : (
              <p className="p-6 text-sm text-muted-foreground">Abrindo…</p>
            )}
          </>
        ) : (
          <>
          {resultadosNoCentro && (
            <div ref={setDestino} className={temResultados ? 'mx-auto flex min-h-0 w-full max-w-4xl flex-1 flex-col' : 'hidden'} />
          )}
          {!(resultadosNoCentro && temResultados) && (
          <div className="flex flex-1 items-center px-10">
            <div className="max-w-md space-y-3">
              <div className="brand-rule" aria-hidden="true" />
              <p className="serif text-2xl font-bold leading-snug">Escolha uma norma na lista para ler o texto aqui.</p>
              <p className="text-sm leading-relaxed text-muted-foreground">
                Cada documento abre com os dispositivos recolhidos: use <strong>Expandir tudo</strong> no topo dele
                ou abra capítulo por capítulo. Os links entre normas funcionam dentro deste leitor.
              </p>
              <p className="text-xs text-muted-foreground">Atalho: <kbd className="rounded border px-1">/</kbd> vai para a busca.</p>
            </div>
          </div>
          )}
          </>
        )}
      </main>

      {/* Consulta no texto (D1): coluna à direita em telas largas, painel sobreposto nas menores.
          Os resultados podem ir para a área central (ver resultadosNoCentro). */}
      {api && normas && (
        <aside
          aria-label="Consulta no texto"
          className={`consulta-panel ${painel ? 'fixed inset-0 z-30 flex md:left-auto md:w-[400px] md:shadow-2xl' : 'hidden'} min-h-0 flex-col border-l bg-background xl:static xl:z-auto xl:flex xl:w-[360px] xl:flex-none xl:shadow-none 2xl:w-[400px]`}
        >
          <ConsultaSQL
            esferaDe={(s) => normas.find((n) => n.arquivo === s)?.esfera}
            nomeDe={(s) => normas.find((n) => n.arquivo === s)?.norma}
            ementaDe={(s) => normas.find((n) => n.arquivo === s)?.ementa}
            ambientalDe={(s) => { const n = normas.find((x) => x.arquivo === s); return !!n && ehAmbiental(categoria(n)) }}
            publicarConsulta={setConsulta}
            abrir={abrirDaConsulta}
            aberto={sel}
            destino={resultadosNoCentro ? destino : null}
            aoMudarResultados={setTemResultados}
            fechar={painel ? () => setPainel(false) : undefined}
          />
        </aside>
      )}
    </div>
  )
}
