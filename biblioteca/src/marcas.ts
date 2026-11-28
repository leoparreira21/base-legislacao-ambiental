// Onde destacar os termos da busca num texto: usado pela faixa de consulta (cartões) e
// pelo leitor (marcas dentro dos dispositivos encontrados). Comparação sem acento e
// sem caixa, sempre a partir do início de uma palavra.

// Normaliza caractere a caractere, para que cada posição continue valendo no texto original.
export function baseDeBusca(texto: string): string {
  let base = ''
  for (let i = 0; i < texto.length; i++) {
    const c = texto[i]
    const n = c.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase()
    base += n.length === 1 ? n : c
  }
  return base
}

// Termos únicos, sem o * de prefixo, das frases para as palavras soltas.
export function prepararTermos(lista: string[]): string[] {
  return [...new Set(lista.map((t) => baseDeBusca(t).replace(/\*$/, '').trim()))]
    .filter((t) => t.length >= 2)
    .sort((a, b) => b.length - a.length)
}

const LETRA = /[\p{L}\p{N}]/u

// Intervalos [início, fim) dos termos no texto, em ordem e sem sobreposição.
export function acharMarcas(texto: string, termos: string[]): [number, number][] {
  const base = baseDeBusca(texto)
  const achadas: [number, number][] = []
  for (const t of termos) {
    let i = base.indexOf(t)
    while (i >= 0) {
      if (i === 0 || !LETRA.test(base[i - 1])) achadas.push([i, i + t.length])
      i = base.indexOf(t, i + t.length)
    }
  }
  achadas.sort((a, b) => a[0] - b[0] || b[1] - a[1])
  const marcas: [number, number][] = []
  let fim = 0
  for (const [a, b] of achadas) {
    if (a < fim) continue
    marcas.push([a, b])
    fim = b
  }
  return marcas
}
