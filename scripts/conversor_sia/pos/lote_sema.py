"""Apoio às revisões dos lotes de resoluções SEMA."""
import csv
import json
import re

from cx_001 import RAIZ, CONSULTAS, sia, campo, ler, nota, trocar

NOTAS = '## Notas de transcrição'


def consolidar(textos, ambitos, lote, descartes=None, incluidas=None):
    """Grava os textos revistos, os índices de consulta e as linhas da fila."""
    descartes = descartes or {}
    caminho = CONSULTAS / 'ambitos.json'
    original = caminho.read_text(encoding='utf-8')
    existentes = json.loads(original)['ambitos']
    linhas = [f'  "{a}": {json.dumps(t.split(" | "))},' for a, t in ambitos.items()
              if t and a not in existentes]
    if linhas:
        chave = ' "ambitos": {\n'
        caminho.write_text(trocar(original, chave, chave + '\n'.join(linhas) + '\n'), encoding='utf-8')

    caminho = CONSULTAS / 'uso-normas.csv'
    with caminho.open(encoding='utf-8-sig', newline='') as f:
        linhas = list(csv.reader(f, delimiter=';'))
    por_slug = {r[0]: r for r in linhas if r}
    for a, s in textos.items():
        if a in por_slug:
            por_slug[a][4] = ler(s, 'situacao')
        else:
            linhas.append([a, ler(s, 'norma'), ler(s, 'tipo'), ler(s, 'esfera'),
                           ler(s, 'situacao'), json.loads(ler(s, 'ementa')), 'norma',
                           ambitos.get(a, ''), 'incluída na conversão', ''])
        corpo = s.split('\n---\n', 1)[1].split(NOTAS)[0]
        citadas = set(re.findall(r'\[\[([a-z0-9-]+)[#|\]]', corpo)) - {a}
        (RAIZ / 'normas' / (a + '.md')).write_text(campo(s, 'cita', sia.fm_list(citadas)), encoding='utf-8')
    with caminho.open('w', encoding='utf-8-sig', newline='') as f:
        csv.writer(f, delimiter=';', lineterminator='\n').writerows(linhas)

    fila = sia.ler_fila()
    for r in fila:
        if r['arquivo'] in descartes and r['fonte'] == 'sia' and r['situacao'] == 'pendente':
            r.update(situacao='descartada', lote=lote, responsavel='codex',
                     obs=(r['obs'] + ' Revogada por ' + descartes[r['arquivo']]).strip())
    with open(sia.FILA, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fila[0], delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(fila)
    sia.marcar(set(textos) if incluidas is None else set(incluidas), 'convertida', lote, responsavel='codex')


def editorial(s, ementa):
    anterior = json.loads(ler(s, 'ementa'))
    s = campo(s, 'ementa', sia.yq(ementa))
    s = re.sub(r'^> \*\*Ementa[^\n]*$', '> **Ementa (síntese editorial):** ' + ementa, s, count=1, flags=re.M)
    return nota(s, f'Síntese editorial baseada no texto. Ementa da ficha: “{anterior}”.')


def item_numerado(s):
    s = re.sub(r'\*\*Disposição \d+ \(sem numeração no original\)\*\* (\{#disposicao\d+\}) (\d+)\. ',
               r'**Item \2** \1 ', s)
    return re.sub(r'^- O ato não tem artigos: .*$', '- A estrutura usa disposições, com os números exibidos na fonte.', s, flags=re.M)


def efeito(s, chave, alvos):
    return campo(s, chave, sia.fm_list(alvos))


def revogada(s, autor, disp, motivo):
    revogadores = set(re.findall(r'\[\[([a-z0-9-]+)', ler(s, 'revogado_por')))
    s = campo(s, 'situacao', 'revogada')
    s = efeito(s, 'revogado_por', revogadores | {autor})
    return re.sub(r'(?m)^(> \*\*Ementa[^\n]*\n)', lambda m: m[0] +
                  f'\n> **Situação:** Revogada por [[{autor}#{disp}]]. {motivo}\n', s, count=1)
