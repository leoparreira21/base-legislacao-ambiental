"""Mede a busca por sentido contra o gabarito (consultas/gabarito-sentido.csv).

Uso: python scripts/avaliar_sentido.py [--url URL] [--saida arquivo.csv]

Para cada pergunta com resposta esperada, chama /api/buscar?modo=sentido (com
lacuna=0, para não gravar a pergunta de teste nas lacunas) e confere:
- posição da primeira norma esperada na lista de normas (acerto@1, acerto@3, MRR);
- quantos dispositivos esperados aparecem na tela (abaixo das normas ou no bloco
  de normas gerais);
- se aparece algo de "nao_deveria_aparecer".
Só lê a API; não muda nada na base.
"""
import argparse
import csv
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
URL = 'https://biblioteca-legislacao-ambiental.leoparreira1007.workers.dev'


def lista(valor):
    return [v.strip() for v in (valor or '').split(';') if v.strip()]


def sem_caput(ref):
    # no D1 o caput do artigo tem id_html "art34", não "art34_cpt" como no Markdown
    return ref[:-4] if ref.endswith('_cpt') else ref


def consultar(url, pergunta):
    q = urllib.parse.urlencode({'modo': 'sentido', 'q': pergunta, 'lacuna': '0'})
    # o Cloudflare recusa (403) o User-Agent padrão do urllib
    pedido = urllib.request.Request(f'{url}/api/buscar?{q}', headers={'User-Agent': 'avaliar-sentido/1.0 (base-legislacao-ambiental)'})
    with urllib.request.urlopen(pedido, timeout=60) as r:
        return json.load(r)


def mostrados(resposta):
    """Normas na ordem da lista e dispositivos mostrados (slug#id)."""
    normas, disps = [], set()
    for n in resposta.get('normas', []):
        normas.append(n['legislacao_slug'])
        for d in n.get('dispositivos', []):
            disps.add(sem_caput(f"{d['legislacao_slug']}#{d.get('dispositivo_id_html') or ''}"))
    for d in resposta.get('dispositivos_gerais', []) + resposta.get('sugestoes', []):
        disps.add(sem_caput(f"{d['legislacao_slug']}#{d.get('dispositivo_id_html') or ''}"))
        if 'sugestoes' in resposta and d['legislacao_slug'] not in normas:
            normas.append(d['legislacao_slug'])  # formato antigo: ordem da 1ª aparição
    return normas, disps


def avaliar(linha, resposta):
    normas, disps = mostrados(resposta)
    esperadas = lista(linha['normas_esperadas'])
    disp_esp = [sem_caput(x) for x in lista(linha['dispositivos_esperados'])]
    proibidos = lista(linha['nao_deveria_aparecer'])
    pos = next((i + 1 for i, s in enumerate(normas) if s in esperadas), None)
    erros = [p for p in proibidos if (p in normas if '#' not in p else sem_caput(p) in disps)]
    return {
        'pergunta': linha['pergunta'],
        'normas_mostradas': len(normas),
        'posicao_norma_esperada': pos if esperadas else '',
        'primeiras_normas': ' ; '.join(normas[:3]),
        'dispositivos_achados': f"{sum(d in disps for d in disp_esp)}/{len(disp_esp)}" if disp_esp else '',
        'erros': ' ; '.join(erros),
        '_esperadas': bool(esperadas), '_pos': pos, '_disp': (sum(d in disps for d in disp_esp), len(disp_esp)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--url', default=URL)
    ap.add_argument('--gabarito', default=str(RAIZ / 'consultas' / 'gabarito-sentido.csv'))
    ap.add_argument('--saida')
    a = ap.parse_args()
    linhas = [l for l in csv.DictReader(open(a.gabarito, encoding='utf-8-sig'), delimiter=';')
              if l['normas_esperadas'].strip() or l['dispositivos_esperados'].strip()]
    res = []
    for l in linhas:
        try:
            res.append(avaliar(l, consultar(a.url.rstrip('/'), l['pergunta'])))
        except Exception as e:  # noqa: BLE001 - registra e segue com as demais
            print(f"ERRO em {l['pergunta']!r}: {e}", file=sys.stderr)
    for r in res:
        print(f"{str(r['posicao_norma_esperada'] or '-'):>3} | {r['dispositivos_achados'] or '-':>5} | "
              f"{r['normas_mostradas']:>2} normas | {r['pergunta'][:60]}{' | ERRO: ' + r['erros'] if r['erros'] else ''}")
    com_norma = [r for r in res if r['_esperadas']]
    pos = [r['_pos'] for r in com_norma]
    d_ach = sum(r['_disp'][0] for r in res)
    d_tot = sum(r['_disp'][1] for r in res)
    print()
    print(f"perguntas avaliadas: {len(res)} (com norma esperada: {len(com_norma)})")
    if com_norma:
        print(f"acerto@1: {sum(p == 1 for p in pos)}/{len(pos)}   acerto@3: {sum(bool(p) and p <= 3 for p in pos)}/{len(pos)}   "
              f"MRR: {sum(1 / p for p in pos if p) / len(pos):.3f}")
    if d_tot:
        print(f"dispositivos esperados mostrados: {d_ach}/{d_tot}")
    print(f"perguntas sem nenhuma norma: {sum(r['normas_mostradas'] == 0 for r in res)}   "
          f"perguntas com erro: {sum(bool(r['erros']) for r in res)}")
    if a.saida:
        campos = ['pergunta', 'normas_mostradas', 'posicao_norma_esperada', 'primeiras_normas', 'dispositivos_achados', 'erros']
        with open(a.saida, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=campos, delimiter=';', extrasaction='ignore')
            w.writeheader()
            w.writerows(res)


if __name__ == '__main__':
    main()
