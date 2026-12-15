"""Funções comuns dos scripts `pos/*.py` de cada lote (edições manuais depois do conversor)."""
import csv
import io
import json
import os
import re
import sys

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
N = os.path.join(RAIZ, 'normas') + os.sep
B = os.path.join(RAIZ, 'consultas') + os.sep
sys.path.insert(0, os.path.join(RAIZ, 'scripts', 'conversor_sia'))
import sia  # noqa: E402

T_ = 'padrão: fora de ambitos.json (transversal)'
S_ = 'setorial em ambitos.json'


def ler(a):
    return open(N + a + '.md', encoding='utf-8').read()


def gravar(a, s):
    open(N + a + '.md', 'w', encoding='utf-8').write(s)


def troca(s, old, new, n=1):
    assert s.count(old) == n, (old[:80], s.count(old))
    return s.replace(old, new)


def nota(s, txt):
    assert '## Notas de transcrição' in s
    return s.rstrip('\n') + '\n- ' + txt + '\n'


def sem_nota_parser(s):
    return re.sub(r'^- Conferência automática do parser: .*\n', '', s, flags=re.M)


def historico(s, linhas):
    if '## Histórico de alterações' not in s:
        s = troca(s, '## Notas de transcrição', '## Histórico de alterações {#historico-alteracoes}\n\n'
                  '| Norma | Dispositivo | Alteração |\n|---|---|---|\n\n## Notas de transcrição')
    i = s.index('## Histórico de alterações')
    j = s.index('\n\n', s.index('|---|---|---|', i))
    return s[:j] + ''.join('\n' + l for l in linhas) + s[j:]


def fm_add(s, campo, slug):
    m = re.search(rf'^{campo}: \[(.*)\]$', s, re.M)
    if not m:
        r = re.search(r'^regulamenta: \[.*\]$', s, re.M)
        s = s[:r.end()] + f'\n{campo}: []' + s[r.end():]
        m = re.search(rf'^{campo}: \[(.*)\]$', s, re.M)
    itens = [x.strip() for x in m.group(1).split(',') if x.strip()]
    novo = f'"[[{slug}]]"'
    if novo not in itens:
        itens.append(novo)
    return s[:m.start()] + f'{campo}: [' + ', '.join(sorted(itens)) + ']' + s[m.end():]


def fm_del(s, campo, slug):
    m = re.search(rf'^{campo}: \[(.*)\]$', s, re.M)
    itens = [x.strip() for x in m.group(1).split(',') if x.strip() and x.strip() != f'"[[{slug}]]"']
    return s[:m.start()] + f'{campo}: [' + ', '.join(itens) + ']' + s[m.end():]


def fm_set(s, campo, valor):
    return re.sub(rf'^{campo}: .*$', f'{campo}: {valor}', s, count=1, flags=re.M)


def recita(s, arquivo):
    corpo = s.split('\n---\n', 1)[1]
    cita = set(re.findall(r'\[\[([a-z0-9-]+)[#|\]]', corpo)) - {arquivo}
    return fm_set(s, 'cita', sia.fm_list(cita))


def tags(TAGS):
    for a, t in TAGS.items():
        s = ler(a)
        s = re.sub(r'^tags: .*$', 'tags: [' + t + ']', s, count=1, flags=re.M)
        gravar(a, s)
    print('tags ok')


def consultas(USO, AMB):
    raw = open(B + 'uso-normas.csv', encoding='utf-8-sig').read()
    ja = {l.split(';', 1)[0] for l in raw.splitlines()}
    out = io.StringIO()
    w = csv.writer(out, delimiter=';', lineterminator='\n')
    for a, (uso, amb, mot) in USO.items():
        if a in ja:
            continue
        fm = ler(a)
        g = lambda k: (re.search(rf'^{k}: "?(.*?)"?$', fm, re.M) or [None, ''])[1]
        w.writerow([a, g('norma'), g('tipo'), g('esfera'), g('situacao'), g('ementa'), uso, amb, mot, ''])
    if out.getvalue():
        with open(B + 'uso-normas.csv', 'a', encoding='utf-8', newline='') as f:
            f.write(out.getvalue())
    s = open(B + 'ambitos.json', encoding='utf-8').read()
    novos = ''.join(f',\n  "{a}": {json.dumps(v, ensure_ascii=False)}' for a, v in AMB.items() if f'"{a}"' not in s)
    if novos:
        i = s.rstrip().rindex('}', 0, len(s.rstrip()) - 1)
        s = s[:i].rstrip() + novos + '\n ' + s[i:]
        open(B + 'ambitos.json', 'w', encoding='utf-8').write(s)
    json.load(open(B + 'ambitos.json', encoding='utf-8'))
    print('consultas ok')
