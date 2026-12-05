import { useEffect, useState } from 'react'

// Levantamento de dados para os pesos da busca (Leo, 05/12/2026): depois de cada busca, só para
// quem tem o token das lacunas, uns 5 termos do vocabulário sorteados por faixa de semelhança
// com a pergunta. Leo marca a relação de cada um com a busca; as respostas vão para o D1.
type Termo = { termo: string; nota: number; faixa: 'alta' | 'media' | 'baixa' }
type Relacao = 'equivalente' | 'geral_especifico' | 'parecido' | 'sem_relacao'
const OPCOES: [Relacao, string, string][] = [
  ['equivalente', 'Equivalente', 'Mesmo valor semântico: um vale pelo outro'],
  ['geral_especifico', 'Geral/específico', 'Um é termo mais geral ou mais específico do outro'],
  ['parecido', 'Parecido', 'Irmão ou relacionado: parecido, mas não equivalente'],
  ['sem_relacao', 'Sem relação', 'Não tem relação com a busca'],
]

type Props = { pergunta: string; modo: string; token: string }

export default function CalibrarTermos({ pergunta, modo, token }: Props) {
  const [termos, setTermos] = useState<Termo[] | null>(null)
  const [marcas, setMarcas] = useState<Record<string, Relacao>>({})
  const [estado, setEstado] = useState<'aberto' | 'enviando' | 'enviado' | 'fechado' | 'erro'>('aberto')

  useEffect(() => {
    const controle = new AbortController()
    fetch('/api/calibrar-termos?' + new URLSearchParams({ token, q: pergunta }), { signal: controle.signal })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => { if (d && Array.isArray(d.termos)) setTermos(d.termos as Termo[]) })
      .catch(() => {})
    return () => controle.abort()
  }, [pergunta, token])

  if (!termos?.length || estado === 'fechado') return null
  if (estado === 'enviado') {
    return <p className="mx-3 mt-2 rounded-md border border-dashed px-3 py-1.5 text-[11px] text-muted-foreground">Calibração registrada. Obrigado.</p>
  }
  const marcados = Object.keys(marcas).length
  const enviar = async () => {
    setEstado('enviando')
    const respostas = termos.filter((t) => marcas[t.termo]).map((t) => ({ ...t, relacao: marcas[t.termo] }))
    try {
      const r = await fetch('/api/calibrar-termos?' + new URLSearchParams({ token }), {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ pergunta, modo, respostas }),
      })
      setEstado(r.ok ? 'enviado' : 'erro')
    } catch { setEstado('erro') }
  }
  return (
    <section aria-label="Calibrar termos" className="mx-3 mt-2 rounded-md border border-dashed border-amber-500/60 bg-amber-50/40 dark:bg-amber-950/20">
      <p className="px-3 pt-1.5 text-[11px] font-semibold uppercase tracking-wider text-amber-700 dark:text-amber-400">Calibrar termos</p>
      <p className="px-3 text-[11px] leading-snug text-muted-foreground">Qual a relação de cada termo com “{pergunta}”? Marque os que quiser e envie.</p>
      <ul className="divide-y divide-dashed px-3 py-1">
        {termos.map((t) => (
          <li key={t.termo} className="flex flex-wrap items-center gap-1.5 py-1">
            <span className="mr-auto text-[12px]">{t.termo} <span className="text-[10px] tabular-nums text-muted-foreground" title={`Semelhança com a pergunta; faixa ${t.faixa}`}>{t.nota.toFixed(2)}</span></span>
            {OPCOES.map(([valor, rotulo, dica]) => (
              <button
                key={valor}
                type="button"
                title={dica}
                aria-pressed={marcas[t.termo] === valor}
                onClick={() => setMarcas((m) => {
                  const novo = { ...m }
                  if (novo[t.termo] === valor) delete novo[t.termo]
                  else novo[t.termo] = valor
                  return novo
                })}
                className={`rounded-full border px-2 py-0.5 text-[10px] ${marcas[t.termo] === valor ? 'border-amber-600 bg-amber-600 text-white' : 'border-amber-500/50 hover:bg-amber-100 dark:hover:bg-amber-900/40'}`}
              >
                {rotulo}
              </button>
            ))}
          </li>
        ))}
      </ul>
      <div className="flex items-center gap-2 px-3 pb-2">
        <button type="button" disabled={!marcados || estado === 'enviando'} onClick={enviar}
          className="rounded border border-amber-600 px-2 py-0.5 text-[11px] font-semibold text-amber-700 disabled:opacity-40 dark:text-amber-400">
          Enviar ({marcados})
        </button>
        <button type="button" onClick={() => setEstado('fechado')} className="text-[11px] text-muted-foreground hover:underline">Pular</button>
        {estado === 'erro' && <span className="text-[11px] text-destructive">Não foi possível enviar.</span>}
      </div>
    </section>
  )
}
