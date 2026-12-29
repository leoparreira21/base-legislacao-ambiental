import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import RotuloDispositivo from './RotuloDispositivo'
import Folhinha from './Folhinha'

// Busca vetorizada (em análise): a pessoa descreve o caso e recebe as normas aplicáveis, julgadas
// por um modelo de IA (POST /api/vetorizada). Tem senha e limite diário. Separada das outras consultas.

type Norma = {
  legislacao_slug: string
  legislacao_nome: string
  legislacao_ementa: string | null
  classe: 'A' | 'B' | 'N' | 'C'
  peso: 1 | 2 | 3
  motivo: string
  dispositivo: { rotulo: string; id_html: string; texto: string } | null
  aspectos: string[]
}
type Resposta = {
  aspectos: string[]
  normas: Norma[]
  fora_da_triagem: { legislacao_slug: string; legislacao_nome: string }[]
  nao_avaliadas: number
  coletas_com_falha: number
  usadas: number
  limite: number
}
type Props = {
  ativa: boolean
  destino: HTMLElement | null
  aoMudarResultados: (tem: boolean) => void
  esferaDe: (slug: string) => string | undefined
  nomeDe: (slug: string) => string | undefined
  ementaDe: (slug: string) => string | undefined
  ambientalDe: (slug: string) => boolean
  abrir: (slug: string, ancora: string) => void
  aberto: { arquivo: string; ancora: string }
}

const CHAVE_SENHA = 'biblioteca-vetorizada'
const MAX_CASO = 6000
const GRUPOS: { classe: Norma['classe']; titulo: string; ajuda: string; recolhido?: boolean }[] = [
  { classe: 'A', titulo: 'Aplica-se', ajuda: 'Um fato do caso aciona a norma.' },
  { classe: 'B', titulo: 'Depende de um fato', ajuda: 'Só se aplica se o fato indicado for confirmado.' },
  { classe: 'N', titulo: 'Não avaliadas', ajuda: 'A IA não respondeu sobre estas: confira você.' },
  { classe: 'C', titulo: 'Descartadas', ajuda: 'A IA leu e considerou que não se aplicam. Confira se alguma ficou de fora por engano.', recolhido: true },
]
const PESO: Record<number, string> = { 1: 'pode impedir a licença', 2: 'cria obrigação', 3: 'complementa' }

// Só na memória da página: no celular, abrir uma norma fecha esta tela, e refazer a busca gastaria
// outra consulta do dia. Some ao recarregar.
let guardado: { caso: string; res: Resposta | null } = { caso: '', res: null }

const lerSenha = () => { try { return localStorage.getItem(CHAVE_SENHA) ?? '' } catch { return '' } }
const gravarSenha = (s: string) => { try { if (s) localStorage.setItem(CHAVE_SENHA, s); else localStorage.removeItem(CHAVE_SENHA) } catch { /* sem armazenamento, pede de novo */ } }

async function chamar(senha: string, caso?: string, signal?: AbortSignal) {
  const r = await fetch('/api/vetorizada', {
    method: caso === undefined ? 'GET' : 'POST',
    // codificada: cabeçalho HTTP não aceita acento
    headers: { Authorization: `Bearer ${encodeURIComponent(senha)}`, 'Content-Type': 'application/json' },
    body: caso === undefined ? undefined : JSON.stringify({ caso }),
    signal,
  })
  const d = await r.json().catch(() => ({ erro: `Erro ${r.status} no servidor.` }))
  if (!r.ok || d.erro) throw Object.assign(new Error(d.erro || `Erro ${r.status} no servidor.`), { status: r.status, usadas: d.usadas })
  return d
}

export default function BuscaVetorizada({ ativa, destino, aoMudarResultados, esferaDe, nomeDe, ementaDe, ambientalDe, abrir, aberto }: Props) {
  const [senha, setSenha] = useState(lerSenha)
  const [digitada, setDigitada] = useState('')
  const [caso, setCaso] = useState(guardado.caso)
  const [res, setRes] = useState<Resposta | null>(guardado.res)
  const [uso, setUso] = useState<{ usadas: number; limite: number } | null>(null)
  const [erro, setErro] = useState('')
  const [carregando, setCarregando] = useState(false)
  const pedido = useRef<AbortController | null>(null)

  useEffect(() => () => pedido.current?.abort(), [])
  useEffect(() => { guardado = { caso, res } }, [caso, res])
  useEffect(() => { aoMudarResultados(!!res) }, [res]) // eslint-disable-line react-hooks/exhaustive-deps

  const falhou = (e: Error & { status?: number; usadas?: number }) => {
    if (e.status === 401) { gravarSenha(''); setSenha('') }
    if (e.usadas !== undefined) setUso((u) => u && { ...u, usadas: e.usadas as number })
    setErro(e.message)
  }
  // confere a senha guardada e mostra quantas consultas restam
  useEffect(() => {
    if (ativa && senha && !uso) chamar(senha).then(setUso).catch(falhou)
  }, [ativa, senha]) // eslint-disable-line react-hooks/exhaustive-deps

  const entrar = async (e: React.FormEvent) => {
    e.preventDefault()
    const s = digitada.trim()
    if (!s) return
    setErro('')
    setCarregando(true)
    try {
      setUso(await chamar(s))
      gravarSenha(s)
      setSenha(s)
      setDigitada('')
    } catch (err) { falhou(err as Error) } finally { setCarregando(false) }
  }

  const buscar = async (e: React.FormEvent) => {
    e.preventDefault()
    if (carregando) return
    setErro('')
    setRes(null)
    setCarregando(true)
    const controle = new AbortController()
    pedido.current = controle
    try {
      const d = (await chamar(senha, caso.trim(), controle.signal)) as Resposta
      setRes(d)
      setUso({ usadas: d.usadas, limite: d.limite })
    } catch (err) {
      if (!controle.signal.aborted) falhou(err as Error)
    } finally {
      if (!controle.signal.aborted) setCarregando(false)
    }
  }

  if (!ativa) return null

  const linha = (n: Norma) => {
    const ementa = ementaDe(n.legislacao_slug) ?? n.legislacao_ementa
    const d = n.dispositivo
    return (
      <li key={n.legislacao_slug} className="py-1.5">
        <button
          onClick={() => abrir(n.legislacao_slug, '')}
          className={`block w-full px-3 py-1 text-left transition-colors ${aberto.arquivo === n.legislacao_slug && !aberto.ancora ? 'bg-accent' : 'hover:bg-muted'}`}
        >
          <span className="flex items-start justify-between gap-2">
            <span className="serif text-[13px] font-semibold leading-snug">{nomeDe(n.legislacao_slug) ?? n.legislacao_nome}{ambientalDe(n.legislacao_slug) && <Folhinha />}</span>
            {(n.classe === 'A' || n.classe === 'B') && (
              <span className={`shrink-0 rounded-full border px-2 py-0.5 text-[11px] font-semibold ${n.peso === 1 ? 'border-primary bg-primary/10 text-primary' : 'text-muted-foreground'}`}>{PESO[n.peso]}</span>
            )}
          </span>
          {n.motivo && <span className="mt-0.5 block text-[13px] leading-snug text-foreground">{n.motivo}</span>}
          {ementa && <span className="mt-0.5 line-clamp-2 block text-[12px] leading-snug text-muted-foreground">{ementa}</span>}
        </button>
        {d && n.classe !== 'C' && (
          <button
            onClick={() => abrir(n.legislacao_slug, d.id_html)}
            className={`ml-3 block border-l border-primary/30 px-2 py-1 text-left transition-colors ${aberto.arquivo === n.legislacao_slug && aberto.ancora === d.id_html ? 'bg-accent' : 'hover:bg-muted'}`}
          >
            <span className="text-xs font-medium text-primary"><RotuloDispositivo rotulo={d.rotulo} /></span>
            <span className="mt-0.5 line-clamp-2 block text-[12px] leading-snug text-foreground/85">{d.texto}</span>
          </button>
        )}
      </li>
    )
  }

  const visiveis = (res?.normas ?? []).filter((n) => esferaDe(n.legislacao_slug) !== undefined)
  const fora = (res?.fora_da_triagem ?? []).filter((n) => esferaDe(n.legislacao_slug) !== undefined)
  const tituloGrupo = 'px-3 py-1.5 text-[11px] font-semibold uppercase tracking-wider text-primary'
  const resultados = res && (
    <section aria-label="Resultados da busca vetorizada" className="min-h-0 flex-1 overflow-y-auto" aria-live="polite">
      <p className="border-b px-4 py-2 text-[12px] leading-snug text-muted-foreground">
        Em análise: a IA pode errar ou deixar norma de fora. Confira o texto antes de usar.
        {res.coletas_com_falha > 0 && ' Parte da coleta falhou nesta consulta: a lista pode estar incompleta.'}
      </p>
      <details className="border-b px-4 py-2 text-[12px]">
        <summary className="cursor-pointer font-medium text-primary">Aspectos procurados · {res.aspectos.length}</summary>
        <p className="mt-1 leading-snug text-muted-foreground">{res.aspectos.join('; ')}. Se faltar algum, escreva-o no caso e busque de novo.</p>
      </details>
      {GRUPOS.map((g) => {
        const lista = visiveis.filter((n) => n.classe === g.classe)
        if (!lista.length) return null
        const corpo = <>
          <p className="px-3 text-[11px] text-muted-foreground">{g.ajuda}</p>
          <ul className="divide-y divide-dashed">{lista.map(linha)}</ul>
        </>
        return g.recolhido
          ? <details key={g.classe} className="border-b"><summary className={`cursor-pointer ${tituloGrupo}`}>{g.titulo} · {lista.length}</summary>{corpo}</details>
          : <section key={g.classe} aria-label={g.titulo} className="border-b pb-1"><h3 className={tituloGrupo}>{g.titulo} · {lista.length}</h3>{corpo}</section>
      })}
      {fora.length > 0 && (
        <details className="border-b">
          <summary className={`cursor-pointer ${tituloGrupo}`}>Tiradas pela súmula · {fora.length}</summary>
          <p className="px-3 text-[11px] text-muted-foreground">A IA tirou estas só pelo nome e pela súmula, sem ler os artigos.</p>
          <ul className="px-3 pb-2 pt-1 text-[12px]">
            {fora.map((n) => (
              <li key={n.legislacao_slug}><button onClick={() => abrir(n.legislacao_slug, '')} className="py-0.5 text-left hover:underline">{nomeDe(n.legislacao_slug) ?? n.legislacao_nome}</button></li>
            ))}
          </ul>
        </details>
      )}
    </section>
  )

  const restam = uso ? Math.max(0, uso.limite - uso.usadas) : null
  return (
    <>
      <div className="space-y-2 border-b px-4 py-3">
        {!senha ? (
          <form onSubmit={entrar} className="space-y-1.5">
            <label htmlFor="senha-vetorizada" className="text-xs font-medium">Senha da busca vetorizada</label>
            <div className="flex gap-1.5">
              <Input id="senha-vetorizada" type="password" autoComplete="current-password" value={digitada} onChange={(e) => setDigitada(e.target.value)} className="h-9 bg-card text-base md:text-sm" />
              <Button type="submit" size="sm" className="h-9" disabled={carregando || !digitada.trim()}>{carregando ? 'Conferindo…' : 'Entrar'}</Button>
            </div>
            <p className="text-[11px] text-muted-foreground">Ela fica guardada neste navegador.</p>
          </form>
        ) : (
          <form onSubmit={buscar} className="space-y-1.5">
            <label htmlFor="caso-vetorizada" className="text-xs font-medium">Descreva o caso</label>
            <textarea
              id="caso-vetorizada" rows={7} maxLength={MAX_CASO} value={caso} onChange={(e) => setCaso(e.target.value)}
              placeholder="Atividade, tipo de licença, município e o que foi visto: água, efluente, resíduos, emissões, produtos armazenados, documentos que faltam…"
              className="w-full resize-y rounded-md border bg-card px-2.5 py-2 text-base leading-snug focus-visible:outline focus-visible:outline-2 focus-visible:outline-ring md:text-sm"
            />
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] text-muted-foreground">{restam === null ? '' : `Restam ${restam} de ${uso?.limite} consultas hoje`}</span>
              <Button type="submit" size="sm" className="h-9" disabled={carregando || caso.trim().length < 15 || restam === 0}>{carregando ? 'Analisando…' : 'Buscar normas'}</Button>
            </div>
            <p className="text-[11px] leading-snug text-muted-foreground">
              {carregando ? 'Leva cerca de 1 minuto: a IA separa o caso em aspectos, procura cada um e julga as normas achadas.'
                : 'Quanto mais fatos, melhor. Não escreva nome de empresa ou de pessoa. O texto do caso não é gravado.'}
            </p>
            <button type="button" onClick={() => { gravarSenha(''); setSenha(''); setUso(null) }} className="text-[11px] text-muted-foreground hover:underline">Esquecer a senha neste navegador</button>
          </form>
        )}
        {erro && <p role="alert" className="text-sm text-destructive">{erro}</p>}
      </div>
      {res && destino && <p className="p-4 text-xs leading-relaxed text-muted-foreground">Os resultados estão na área central. Ao abrir uma norma, eles passam para esta coluna.</p>}
      {destino ? resultados && createPortal(resultados, destino) : resultados}
    </>
  )
}
