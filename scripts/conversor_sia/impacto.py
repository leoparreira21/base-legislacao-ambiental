"""Relatório de impacto de um lote: para cada norma do lote, as normas da BASE que ela altera/revoga/regulamenta
(com a frase do texto em que aparece o link) e as normas da base que já a citam. Só lê; não grava nada.
Uso: python scripts/conversor_sia/impacto.py <arquivo> [<arquivo> ...]"""
import glob
import os
import re
import sys

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
N = os.path.join(RAIZ, 'normas') + os.sep
base = {os.path.basename(p)[:-3] for p in glob.glob(N + '*.md')}


def campo(s, c):
    m = re.search(rf'^{c}: \[(.*)\]$', s, re.M)
    return re.findall(r'\[\[([^\]|#]+)', m.group(1)) if m else []


def frase(s, alvo):
    corpo = s.split('\n---\n', 1)[1]
    achados = []
    for m in re.finditer(rf'\[\[{re.escape(alvo)}[#|\]]', corpo):
        i = max(corpo.rfind('\n', 0, m.start()), m.start() - 160)
        achados.append(re.sub(r'\s+', ' ', corpo[i:m.end() + 140]).strip())
    return achados[:2]


for a in sys.argv[1:]:
    s = open(N + a + '.md', encoding='utf-8').read()
    print(f'== {a}')
    for c in ('altera', 'revoga', 'regulamenta'):
        for alvo in campo(s, c):
            if alvo in base:
                print(f'  {c} {alvo} (NA BASE)')
                for f in frase(s, alvo):
                    print(f'      “…{f}…”')
            else:
                print(f'  {c} {alvo} (fora da base)')
    fora = [x for x in campo(s, 'alterado_por') + campo(s, 'revogado_por') if x in base]
    if fora:
        print('  recíprocos já na base:', ', '.join(fora))
    citantes = [os.path.basename(p)[:-3] for p in glob.glob(N + '*.md')
                if os.path.basename(p)[:-3] != a and f'[[{a}' in open(p, encoding='utf-8').read()]
    if citantes:
        print(f'  citada por {len(citantes)}: ' + ', '.join(sorted(citantes)[:6]) + (' ...' if len(citantes) > 6 else ''))
