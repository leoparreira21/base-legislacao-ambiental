"""Pesos das tags por norma, usados na ordem da busca por sentido (regra de Leo, 30/12/2026).

Para cada tag temática, a norma soma:
- 4 se a súmula, a nota verde ou o nome popular trazem o assunto da tag (conta uma vez);
- 3 se a norma define o termo da tag (lista de definições);
- 2 se a tag está no frontmatter;
- 1 se a norma é citada nos considerandos de outra que tem a tag na súmula. Só passam as tags da
  súmula de quem cita (senão as leis gerais, citadas por quase todas, herdariam tudo), e não em cadeia.

A tag vale pelas suas palavras (com plural e preposições) e pelas expressões equivalentes de
consultas/formas-tags.json. Normas revogadas, auxiliares e tags sem tema (tags-sem-tema.json) ficam fora.

Uso: python scripts/pesos_tags.py TAG   (lista as normas da tag, da mais pesada para a menos)
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PESO_SUMULA, PESO_DEFINICAO, PESO_TAG, PESO_CONSIDERANDO = 4, 3, 2, 1
MAX_PALAVRAS_NO_MEIO = 1  # "emissão de poluentes atmosféricos" vale por "emissão atmosférica"
VAZIAS = set('a o e as os de da do das dos em no na nos nas um uma uns umas por para pelo pela pelos pelas com sem que se ou ao aos'.split())
ABRE_DEFINICOES = re.compile(r'(entende-se|consideram?-se|adotam?-se|sao adotad|define-se|definicoes|definem-se)')
LISTA_SEGUE = re.compile(r'(seguintes|por:|como:|definicoes|conceitos|:\s*(\^|$))')
ITEM = re.compile(r'(?:\*\*)?(?:[ivxlc]+|[a-z]|\d+)(?:\*\*)?\s*[-–—).]+(?:\*\*)?\s*\**([^:–—]{3,80}?)\**\s*(?::|–|—| - )')
ANCORADO = re.compile(r'^\W*\*\*([^*]+)\*\*\s*\{#[^}]+\}\s*(.*)$')  # "- **Art. 2º, caput, inciso I** {#...} termo: ..."
TERMO = re.compile(r'^\W*([^:]{3,80}?)\**\s*(?::| - )')


def sem_acento(t):
    return unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()


def radical(w):
    """O mesmo radical de cloudflare/biblioteca/worker.mjs."""
    if w[0].isdigit() or len(w) <= 3:
        return w
    if w.endswith(('oes', 'aes')):
        w = w[:-3] + 'ao'
    elif w.endswith('ais'):
        w = w[:-3] + 'al'
    elif w.endswith('eis'):
        w = w[:-3] + 'el'
    elif w.endswith('ns'):
        w = w[:-2] + 'm'
    elif w.endswith(('res', 'zes')):
        w = w[:-2]
    elif w.endswith('s') and not w.endswith('ss'):
        w = w[:-1]
    if len(w) > 4 and w[-1] in 'aoe':
        w = w[:-1]
    return w


def radicais(t):
    return [radical(w) for w in re.findall(r'[a-z0-9]+', sem_acento(t)) if w not in VAZIAS]


def contem(texto, frase):
    """As palavras da frase aparecem no texto, na ordem, com até uma palavra alheia entre duas delas."""
    for i, w in enumerate(texto):
        if w != frase[0]:
            continue
        pos = i
        for p in frase[1:]:
            pos = next((k for k in range(pos + 1, min(pos + 2 + MAX_PALAVRAS_NO_MEIO, len(texto))) if texto[k] == p), None)
            if pos is None:
                break
        else:
            return True
    return False


def definidos(corpo):
    """Termos definidos pela norma, em radicais."""
    termos, dentro = [], False
    corpo = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', corpo.split('## Notas de transcri')[0])
    for linha in corpo.split('\n'):
        x = sem_acento(linha.replace('–', '-').replace('—', '-'))
        if ABRE_DEFINICOES.search(x) and LISTA_SEGUE.search(x):
            dentro = True
        elif dentro and re.search(r'^#{1,6} .*art', x):
            dentro = False
        elif dentro:
            a = ANCORADO.match(x)
            if a and not re.search(r'inciso|alinea|item|numero', a[1]):
                dentro = False
                continue
            m = TERMO.match(a[2]) if a else ITEM.search(x)
            if m:
                termos.append(radicais(re.sub(r'\([^)]*\)', ' ', m[1])))
    return termos


def citadas_nos_considerandos(corpo):
    linhas = [l for l in corpo.split('\n') if re.match(r'\W*(considerando|tendo em vista)', sem_acento(l))]
    return {m for l in linhas for m in re.findall(r'\[\[([a-z0-9-]+)', l)}


def tags_sem_tema(raiz=RAIZ):
    d = json.loads((raiz / 'consultas' / 'tags-sem-tema.json').read_text(encoding='utf-8'))
    return set(d['natureza_da_citacao']) | set(d['procedimento_sem_tema'])


def ler_formas(raiz=RAIZ):
    return json.loads((raiz / 'consultas' / 'formas-tags.json').read_text(encoding='utf-8'))['formas']


def ler_amplas(raiz=RAIZ):
    return set(json.loads((raiz / 'consultas' / 'formas-tags.json').read_text(encoding='utf-8'))['amplas'])


def ler_normas(raiz=RAIZ):
    notas = json.loads((raiz / 'consultas' / 'notas-verdes.json').read_text(encoding='utf-8'))
    normas = {}
    for f in sorted((raiz / 'normas').glob('*.md')):
        texto = f.read_text(encoding='utf-8')
        fim = texto.find('\n---', 4)
        fm = texto[:fim]

        def campo(c):
            m = re.search(rf'^{c}:[ \t]*(.*)$', fm, re.M)
            return m[1].strip().strip('"') if m else ''
        m = re.search(r'^tags:\s*\[(.*?)\]', fm, re.M | re.S)
        tags = [x.strip().strip('"\'') for x in m[1].split(',') if x.strip()] if m else []
        normas[f.stem] = dict(tags=tags, ementa=campo('ementa'), nomes=campo('nomes_alternativos'),
                              nota=notas.get(f.stem, ''), situacao=campo('situacao'), corpo=texto[fim:])
    return normas


def frases_da_tag(tag, formas):
    return [r for r in (radicais(f) for f in [tag.replace('-', ' '), *formas.get(tag, [])]) if r]


def calcular(normas, formas):
    """{tag: {slug: soma dos pesos}} das normas vigentes."""
    return calcular_com_sumula(normas, formas)[0]


def calcular_com_sumula(normas, formas):
    """Os pesos e {tag: [slugs]} das normas que trazem o assunto na súmula, na nota verde ou no nome popular."""
    vigentes = {s: n for s, n in normas.items() if n['situacao'] != 'revogada'}
    fora = tags_sem_tema()
    frases = {t: frases_da_tag(t, formas) for t in sorted({t for n in vigentes.values() for t in n['tags']} - fora)}
    na_sumula, pesos = {}, {t: {} for t in frases}

    def somar(tag, slug, peso):
        pesos[tag][slug] = pesos[tag].get(slug, 0) + peso
    for s, n in vigentes.items():
        partes = [radicais(n[c]) for c in ('ementa', 'nota', 'nomes')]
        palavras = {w for p in partes for w in p}
        termos = {tuple(t) for t in definidos(n['corpo'])}
        na_sumula[s] = {t for t, fs in frases.items() if any(palavras.issuperset(f) and any(contem(p, f) for p in partes) for f in fs)}
        for t in na_sumula[s]:
            somar(t, s, PESO_SUMULA)
        for t, fs in frases.items():
            if any(tuple(f) in termos for f in fs):
                somar(t, s, PESO_DEFINICAO)
        for t in set(n['tags']) & frases.keys():
            somar(t, s, PESO_TAG)
    herdadas = {}
    for s, n in vigentes.items():
        for c in citadas_nos_considerandos(n['corpo']) - {s}:
            if c in vigentes:
                herdadas.setdefault(c, set()).update(na_sumula[s])
    for s, tags in herdadas.items():
        for t in tags:
            somar(t, s, PESO_CONSIDERANDO)
    return {t: p for t, p in pesos.items() if p}, {t: [s for s in na_sumula if t in na_sumula[s]] for t in frases}


def main():
    pesos = calcular(ler_normas(), ler_formas())
    if len(sys.argv) < 2 or sys.argv[1] not in pesos:
        raise SystemExit(f'uso: pesos_tags.py TAG ({len(pesos)} tags com peso)')
    for s, p in sorted(pesos[sys.argv[1]].items(), key=lambda x: (-x[1], x[0])):
        print(p, s)


if __name__ == '__main__':
    main()
