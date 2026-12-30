#!/usr/bin/env python3
"""Classifica as normas em diretoras, mistas e auxiliares (decisão de Leo, 17/12/2026).

- diretora: não altera nem revoga outra norma (campos `altera` e `revoga` vazios);
- mista: altera ou revoga outra norma, mas tem ao menos um artigo com conteúdo próprio;
- auxiliar: altera ou revoga outra norma e todos os artigos dela são alteração, revogação,
  vigência ou vetado. Só existe para mudar a norma diretora, cujo texto compilado já traz a
  alteração.

As auxiliares ficam em `normas/auxiliares/`, com `papel: auxiliar` e sem tags, e não aparecem no
resultado de nenhuma busca (simples, avançada e por sentido); a página delas continua existindo,
porque a norma diretora aponta para ela.

Uso:
  python scripts/classificar_normas.py               # relatório (não muda nada)
  python scripts/classificar_normas.py --aplicar     # move as auxiliares e ajusta frontmatter, âmbito e planilha
  python scripts/classificar_normas.py --json ARQ    # grava a classificação de cada norma
"""
import argparse
import collections
import csv
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / 'normas'
AUX = PASTA / 'auxiliares'

# Padrões de artigo que só mexem em outra norma (alteração, inclusão, revogação, retificação...).
ALT=re.compile(r"(?i)(passa(m)? a vigorar|vigorar com a(s)? seguinte|fica(m)? (acrescid|inclu[íi]d|alterad|revogad|suprimid|renumerad|substitu[íi]d)|[ée] acrescid|s[ãa]o acrescid|d[áa]-se nova reda|nova reda[çc][ãa]o|revoga(m)?-se|^\s*revoga|ficam? sem efeito|torna(m)?(-se)? sem efeito|altera(m)?-se|^\s*(o|a)s? .{0,80}passa(m)? a ter|acrescenta(m)?(-se)?|inclui(-se)?|suprime(-se)?|acresce(m)?(-se)?|[ée] revogad|s[ãa]o revogad|[ée] alterad|s[ãa]o (alterad|inserid)|passando (o|a|os|as) .{0,60} a ter|passa(m)? a denominar|substitu(i|ir|em|em-se)|torna(r)? sem efeito|reconhece(r)? a revoga|revoga[çc][ãa]o d|esta (lei|resolu[çc][ãa]o|portaria|instru[çc][ãa]o normativa|decreto|lei complementar) altera|altera (o|a|os|as) )")
NEUTRO=re.compile(r"(?i)^\s*\(?\s*(vetado|revogado)\s*\)?\.?\s*$|permanece(m)? inalterad|permanece(m)? em vigor")
VIG=re.compile(r"(?i)(entra\w* em vigor|vig[eê]ncia|vigorar[áa] a partir|produz(ir[áa])? efeitos|revogadas? as disposi[çc][õo]es em contr[áa]rio|revogam-se as disposi)")
def blocos(t):
    corpo=t[t.find('\n---',4)+4:]
    corpo=re.split(r'\n## (?:Relação|Observações de aplicação|Notas de transcrição|Histórico de alterações|ANEXO|Anexo)',corpo)[0]
    partes=re.split(r'\n#{6} (?:Art\.|Artigo)[^\n]*\{#(art[^}]+)\}',corpo)
    bs=list(zip(partes[1::2],partes[2::2]))
    if not bs:  # normas sem artigos: disposições numeradas pelo conversor
        bs=[(m.group(1), '{#'+m.group(1)+'_cpt} '+m.group(2)) for m in re.finditer(r'\{#((?:disposicao|inc)\d+)\}\s*(.*)', corpo)]
    return bs
def classe_art(txt):
    if '_alt' in txt or re.search(r'^>\s*\*\*Nova reda',txt,re.M): return 'alt'
    cap=re.search(r'\{#(?:art|disposicao|inc)[^}_]*_cpt\}\s*(.*)',txt); cap=cap.group(1) if cap else txt[:400]
    if '[[' in cap and not cap.lstrip().startswith('[[#') and re.search(r'(?i)\b(exclu\w*|inclu\w*|prorroga\w*|retifica\w*|ratifica\w*|convalida\w*|substitu\w*|suspend\w*)\b', cap) and re.search(r'\[\[(?!#)', cap): return 'alt'
    cap=re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]',r'\1',cap); cap=re.sub(r'\*|#\w[\w-]*','',cap)
    if NEUTRO.search(cap): return 'vig'
    if ALT.search(cap): return 'alt'
    if VIG.search(cap): return 'vig'
    return 'proprio'


def relacoes(fm, campo):
    m = re.search(rf'^{campo}:\s*(.*)$', fm, re.M)
    return re.findall(r'\[\[([a-z0-9-]+)', m.group(1)) if m else []


def classificar(texto):
    """Devolve (papel, contagem dos artigos por classe)."""
    fm = texto[4:texto.find('\n---', 4)]
    if not (relacoes(fm, 'altera') or relacoes(fm, 'revoga')):
        return 'diretora', {}
    bs = blocos(texto)
    c = collections.Counter(classe_art(b) for _, b in bs)
    if not bs or c['proprio']:
        return 'mista', dict(c)
    return 'auxiliar', dict(c)


def aplicar(arquivo):
    """Move para normas/auxiliares/, marca papel: auxiliar e zera as tags."""
    t = arquivo.read_text(encoding='utf-8')
    fim = t.find('\n---', 4)
    fm, resto = t[4:fim], t[fim:]
    fm = re.sub(r'^tags:.*$', 'tags: []', fm, flags=re.M)
    if not re.search(r'^papel:', fm, re.M):
        fm = re.sub(r'^(situacao:.*)$', r'\1\npapel: auxiliar', fm, count=1, flags=re.M)
    AUX.mkdir(exist_ok=True)
    (AUX / arquivo.name).write_text('---\n' + fm + resto, encoding='utf-8')
    arquivo.unlink()


def tirar_das_consultas(slugs):
    """Âmbito e linha da planilha de uso das auxiliares: elas não são resultado de busca."""
    p = RAIZ / 'consultas' / 'ambitos.json'
    s = p.read_text(encoding='utf-8')
    for slug in slugs:  # remove a entrada inteira, no formato de uma ou várias linhas
        s = re.sub(r'\n  "' + re.escape(slug) + r'": \[[^\]]*\],?', '', s)
    s = re.sub(r',(\s*\n\s*\})', r'\1', s)  # vírgula sobrando antes do fecho
    json.loads(s)
    p.write_text(s, encoding='utf-8')
    p = RAIZ / 'consultas' / 'uso-normas.csv'
    with open(p, encoding='utf-8-sig', newline='') as f:
        linhas = list(csv.reader(f, delimiter=';'))
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        csv.writer(f, delimiter=';', lineterminator='\n').writerows([l for l in linhas if not l or l[0] not in slugs])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--aplicar', action='store_true')
    ap.add_argument('--json')
    a = ap.parse_args()
    res = {}
    for p in sorted(PASTA.glob('*.md')):
        papel, c = classificar(p.read_text(encoding='utf-8'))
        res[p.stem] = {'papel': papel, **c}
    cont = collections.Counter(v['papel'] for v in res.values())
    print(f"{len(res)} normas em normas/: {cont['diretora']} diretoras, {cont['mista']} mistas, {cont['auxiliar']} auxiliares")
    aux = [s for s, v in res.items() if v['papel'] == 'auxiliar']
    if a.json:
        Path(a.json).write_text(json.dumps(res, ensure_ascii=False, indent=0), encoding='utf-8')
    if a.aplicar and aux:
        for s in aux:
            aplicar(PASTA / f'{s}.md')
        tirar_das_consultas(set(aux))
        print(f'{len(aux)} auxiliares movidas para normas/auxiliares/')
    elif aux:
        print('auxiliares:', ', '.join(aux[:20]), '...' if len(aux) > 20 else '')


if __name__ == '__main__':
    main()
