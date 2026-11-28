import { acharMarcas, prepararTermos } from './marcas'

// Marca, no documento da norma, só os termos da busca dentro dos dispositivos encontrados.
// O dispositivo em si não recebe fundo: nem o da classe de ocorrência, nem o da classe
// .alvo, que as páginas geradas põem no dispositivo da âncora (#id).
// O atributo é lido pelo controlador de <details> das páginas geradas: no modo de
// localização, abrir um artigo não deve expandir também todos os dispositivos irmãos.
export function marcarOcorrencias(doc: Document, ids: string[], termos: string[]) {
  const estados = [...doc.querySelectorAll('details')].map((el) => [el, el.open] as const)
  const alvos = ids.map((id) => doc.getElementById(id)).filter((el): el is HTMLElement => !!el)
  const estilo = doc.createElement('style')
  const ativo = 'html[data-localizar-ocorrencias]'
  estilo.textContent = `
    mark.termo-consulta { background: var(--marca); color: var(--marca-texto); border-radius: 2px; padding: 0 1px; }
    .ocorrencia-consulta-atual mark.termo-consulta { outline: 2px solid var(--realce); outline-offset: 1px; }
    .ocorrencia-consulta { scroll-margin-top: 80px; }
    ${ativo} .alvo, ${ativo} td.alvo, ${ativo} tr.alvo td { background: none; color: inherit; }
    ${ativo} .alvo summary, ${ativo} .alvo a { color: var(--realce); }
    ${ativo} .alvo .texto { color: inherit; }
    ${ativo} .alvo .revogado > summary, ${ativo} .alvo .revogado .texto, ${ativo} .alvo del { color: var(--revogado); }
  `
  doc.head.appendChild(estilo)
  doc.documentElement.dataset.localizarOcorrencias = 'true'
  estados.forEach(([el]) => { el.open = false })
  const lista = prepararTermos(termos)
  const marcas: HTMLElement[] = []
  alvos.forEach((el) => {
    el.classList.add('ocorrencia-consulta')
    for (let p: HTMLElement | null = el; p; p = p.parentElement) {
      if (p.tagName === 'DETAILS') (p as HTMLDetailsElement).open = true
    }
    marcas.push(...marcarTermos(doc, el, lista))
  })
  return () => {
    marcas.forEach((m) => {
      const pai = m.parentNode
      m.replaceWith(...m.childNodes)
      pai?.normalize()
    })
    alvos.forEach((el) => el.classList.remove('ocorrencia-consulta', 'ocorrencia-consulta-atual'))
    // Restaura a leitura que estava aberta antes de ativar o localizador.
    estados.forEach(([el, aberto]) => { el.open = aberto })
    delete doc.documentElement.dataset.localizarOcorrencias
    estilo.remove()
  }
}

// Só o texto do próprio dispositivo: os dispositivos filhos (outro id) ficam de fora.
function marcarTermos(doc: Document, el: HTMLElement, termos: string[]): HTMLElement[] {
  if (!termos.length) return []
  const nos: Text[] = []
  const percurso = doc.createTreeWalker(el, NodeFilter.SHOW_TEXT)
  for (let no = percurso.nextNode(); no; no = percurso.nextNode()) {
    if (no.parentElement?.closest('[id]') === el && !no.parentElement.closest('summary')) nos.push(no as Text)
  }
  const criadas: HTMLElement[] = []
  for (const no of nos) {
    let resto = no
    let desloc = 0
    for (const [a, b] of acharMarcas(no.data, termos)) {
      const trecho = resto.splitText(a - desloc)
      resto = trecho.splitText(b - a)
      const mark = doc.createElement('mark')
      mark.className = 'termo-consulta'
      trecho.replaceWith(mark)
      mark.appendChild(trecho)
      criadas.push(mark)
      desloc = b
    }
  }
  return criadas
}
