"""Mede a busca por sentido contra o gabarito (consultas/gabarito-sentido.csv).

Uso: python scripts/avaliar_sentido.py [--url URL] [--saida arquivo.csv]
     python scripts/avaliar_sentido.py --calibrar --token TOKEN [--saida arquivo.csv]

Para cada pergunta com resposta esperada, chama /api/buscar?modo=sentido (com
lacuna=0, para não gravar a pergunta de teste nas lacunas) e confere:
- posição da primeira norma esperada na lista de normas (acerto@1, acerto@3, MRR);
- quantos dispositivos esperados aparecem na tela (abaixo das normas ou no bloco
  de normas gerais);
- se aparece algo de "nao_deveria_aparecer".

Com --calibrar (token das lacunas em --token ou na variável LACUNAS_TOKEN, enviado no
cabeçalho Authorization, não na URL; na sessão na nuvem, com o token guardado como segredo
de rede do host do Worker, passe --token proxy e o proxy põe o valor real), chama
/api/sentido-diagnostico, que devolve as notas SEM o corte: as 50 primeiras normas e a
nota exata das normas esperadas, mesmo fora delas. Para cada pergunta, mostra a nota da
norma esperada e a da norma errada mais bem colocada; depois simula notas mínimas de
0,50 a 0,66 para as normas: quantas perguntas acertariam (esperada com nota >= corte ou
com âmbito citado), quantas normas erradas entrariam em média e quantas perguntas
ficariam vazias. Normas revogadas não contam como erradas (a busca as esconde por padrão). A melhor nota mínima é a que separa as esperadas das erradas. A
simulação não conta a entrada de norma por dispositivo (nota >= NOTA_MINIMA), que não
muda com o corte das normas.
Só lê a API; não muda nada na base.
"""
import argparse
import csv
import json
import os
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


def obter(url, rota, params, token=None):
    # o Cloudflare recusa (403) o User-Agent padrão do urllib
    cabecalhos = {'User-Agent': 'avaliar-sentido/1.0 (base-legislacao-ambiental)'}
    if token:
        # no cabeçalho, não na URL: não fica em logs, e o proxy da sessão na nuvem pode injetá-lo
        cabecalhos['Authorization'] = f'Bearer {token}'
    pedido = urllib.request.Request(f'{url}{rota}?{urllib.parse.urlencode(params)}', headers=cabecalhos)
    with urllib.request.urlopen(pedido, timeout=60) as r:
        return json.load(r)


def consultar(url, pergunta):
    return obter(url, '/api/buscar', {'modo': 'sentido', 'q': pergunta, 'lacuna': '0'})


CORTES = [round(0.50 + 0.02 * i, 2) for i in range(9)]  # 0,50 a 0,66


def diagnostico(url, token, linha):
    esperadas = [x for x in lista(linha['normas_esperadas']) if '#' not in x]
    r = obter(url, '/api/sentido-diagnostico', {'q': linha['pergunta'], 'n': 50, 'esperadas': ','.join(esperadas)}, token)
    citadas = set(r.get('ambitos_citados') or {})
    validas = [e for e in r.get('esperadas', []) if e.get('encontrada') and e.get('uso') != 'dispositivo']
    # a busca esconde as revogadas por padrão: não contam como erradas
    erradas = [n for n in r.get('normas', []) if n['norma'] not in esperadas and n.get('uso') != 'dispositivo'
               and n.get('situacao') != 'revogada']
    # norma errada com âmbito citado entra com qualquer nota
    revogadas = {n['norma'] for n in r.get('normas', []) if n.get('situacao') == 'revogada'}
    erradas_citadas = {s for s in citadas if s not in esperadas and s not in revogadas}
    return {
        'pergunta': linha['pergunta'],
        'nota_esperada': max((e['nota'] for e in validas if e.get('nota') is not None), default=None),
        'posicao_esperada': min((e['posicao'] for e in validas if e.get('posicao')), default=None),
        'esperada_citada': any(e.get('ambito_citado') for e in validas),
        'sem_esperada_valida': not validas,
        'maior_errada': erradas[0]['norma'] if erradas else '',
        'nota_maior_errada': erradas[0]['nota'] if erradas else None,
        '_notas_erradas': [n['nota'] for n in erradas if n['norma'] not in erradas_citadas],
        '_erradas_citadas': len(erradas_citadas),
        '_saturado': len(r.get('normas', [])) >= 50,
    }


def calibrar(url, token, linhas, saida):
    res, falhas = [], 0
    for l in linhas:
        if not lista(l['normas_esperadas']):
            continue
        try:
            res.append(diagnostico(url, token, l))
        except Exception as e:  # noqa: BLE001 - registra e segue com as demais
            falhas += 1
            print(f"FALHA em {l['pergunta']!r}: {e}", file=sys.stderr)
    fmt = lambda v: '  -  ' if v is None else f'{v:.3f}'
    print('esperada | posição | maior errada | âmbito | pergunta')
    for r in res:
        marca = ' (esperada só de uso "dispositivo" ou fora do D1)' if r['sem_esperada_valida'] else ''
        print(f"   {fmt(r['nota_esperada'])} | {str(r['posicao_esperada'] or '>50'):>7} | {fmt(r['nota_maior_errada'])} "
              f"{r['maior_errada'][:28]:<28} | {'sim' if r['esperada_citada'] else 'não':>6} | {r['pergunta'][:50]}{marca}")
    validas = [r for r in res if not r['sem_esperada_valida']]
    print()
    print(f'perguntas: {len(validas)} com norma esperada de uso "norma" ou "ambos"; falhas de consulta: {falhas}')
    if not validas:
        if falhas:
            sys.exit(1)
        return
    print('corte | acertam | erradas por pergunta (média) | vazias')
    for c in CORTES:
        acertos = sum(r['esperada_citada'] or (r['nota_esperada'] is not None and r['nota_esperada'] >= c) for r in validas)
        n_err = [sum(v >= c for v in r['_notas_erradas']) + r['_erradas_citadas'] for r in validas]
        satur = any(r['_saturado'] and sum(v >= c for v in r['_notas_erradas']) == len(r['_notas_erradas']) for r in validas)
        vazias = sum(1 for r, e in zip(validas, n_err) if e == 0 and not (r['esperada_citada'] or (r['nota_esperada'] or 0) >= c))
        print(f" {c:.2f} | {acertos:>3}/{len(validas)} | {sum(n_err) / len(n_err):>6.1f}{'+' if satur else ' '} | {vazias:>3}")
    print('(+ = alguma pergunta teve as 50 primeiras normas acima do corte: a média é um mínimo)')
    if saida:
        campos = ['pergunta', 'nota_esperada', 'posicao_esperada', 'esperada_citada', 'maior_errada', 'nota_maior_errada']
        with open(saida, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=campos, delimiter=';', extrasaction='ignore')
            w.writeheader()
            w.writerows(res)
    if falhas:
        sys.exit(1)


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
    ap.add_argument('--calibrar', action='store_true', help='simula notas mínimas das normas pelo /api/sentido-diagnostico')
    ap.add_argument('--token', default=os.environ.get('LACUNAS_TOKEN'), help='token das lacunas (ou variável LACUNAS_TOKEN)')
    a = ap.parse_args()
    linhas = [l for l in csv.DictReader(open(a.gabarito, encoding='utf-8-sig'), delimiter=';')
              if l['normas_esperadas'].strip() or l['dispositivos_esperados'].strip()]
    if a.calibrar:
        if not a.token:
            sys.exit('--calibrar precisa do token das lacunas (--token ou LACUNAS_TOKEN)')
        return calibrar(a.url.rstrip('/'), a.token, linhas, a.saida)
    res, falhas = [], 0
    for l in linhas:
        try:
            res.append(avaliar(l, consultar(a.url.rstrip('/'), l['pergunta'])))
        except Exception as e:  # noqa: BLE001 - registra e segue com as demais
            falhas += 1
            print(f"FALHA em {l['pergunta']!r}: {e}", file=sys.stderr)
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
          f"perguntas com norma que não deveria aparecer: {sum(bool(r['erros']) for r in res)}   "
          f"falhas de consulta: {falhas}")
    if a.saida:
        campos = ['pergunta', 'normas_mostradas', 'posicao_norma_esperada', 'primeiras_normas', 'dispositivos_achados', 'erros']
        with open(a.saida, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=campos, delimiter=';', extrasaction='ignore')
            w.writeheader()
            w.writerows(res)
    if falhas:
        sys.exit(1)


if __name__ == '__main__':
    main()
