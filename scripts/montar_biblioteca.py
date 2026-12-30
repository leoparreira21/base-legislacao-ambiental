"""Monta a pasta da biblioteca publicada no Cloudflare (Worker com arquivos estáticos).

Uso: python scripts/montar_biblioteca.py [saida]   (padrão: _biblioteca)

Conteúdo: site/biblioteca.html como página inicial (e também como biblioteca.html),
as páginas de consulta de html/ regeradas a partir das normas e as imagens dos anexos,
que as páginas citam como ../normas/anexos/imagens/, e sentido/config.json (uso e âmbito
de cada norma e sinônimos), lido pelo Worker na busca por sentido.
A configuração do Worker fica em cloudflare/biblioteca/wrangler.jsonc.
"""
import csv
import json
import shutil
import subprocess
import re
import sys
import unicodedata
from pathlib import Path

import pesos_tags

RAIZ = Path(__file__).resolve().parent.parent
USOS = {'norma', 'dispositivo', 'ambos'}
LEIS = {'lei', 'lei-complementar', 'decreto-lei'}


def grupo_da_norma(arquivo):
    """Grupo da norma para a ordem dos primeiros lugares da busca por sentido (decisão de Leo,
    04/12/2026): "decreto_reg" (decreto que regulamenta lei, pelo campo regulamenta), "lei"
    (lei, lei complementar, decreto-lei), "in" (instrução normativa), "conama_cema" (resoluções
    do CONAMA e do CEMA) ou "outra"."""
    texto = arquivo.read_text(encoding='utf-8')
    fm = texto[4:texto.find('\n---', 4)] if texto.startswith('---\n') else ''
    campo = lambda nome: (re.search(rf'^{nome}:\s*(.*)$', fm, re.M) or [None, ''])[1]
    tipo, slug = campo('tipo').strip().strip('"'), arquivo.stem
    if tipo == 'decreto' and re.search(r'\[\[(lei|decreto-lei)-', campo('regulamenta')):
        return 'decreto_reg'
    if tipo in LEIS:
        return 'lei'
    if tipo == 'instrucao-normativa':
        return 'in'
    if slug.startswith(('resolucao-conama-', 'resolucao-cema-')):
        return 'conama_cema'
    return 'outra'


def vocabulario(normas, sinonimos, hierarquia, consultas):
    """Termos para a calibração (painel "Calibrar termos" da biblioteca): expressões de âmbito,
    equivalências, hierarquia, relacionados e termos derivados da CNAE, sem acento e sem repetição."""
    termos = [t for n in normas.values() for t in n.get('ambito', [])]
    termos += [t for k, v in sinonimos.items() if not k.startswith('_') for t in [k, *v]]
    for chave in ('termos_gerais', 'relacionados', 'excecoes_sobe'):
        for k, v in hierarquia.get(chave, {}).items():
            if not k.startswith('_'):
                termos += [k, *[x for x in v if isinstance(x, str)]]
    cnae = consultas / 'cnae.json'
    if cnae.exists():
        for sub in json.loads(cnae.read_text(encoding='utf-8')).get('subclasses', {}).values():
            termos += sub.get('termos_derivados', [])
    tira = lambda t: unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower().strip()
    return sorted({tira(t) for t in termos if isinstance(t, str) and len(tira(t)) > 2})


def config_sentido(destino):
    """Configuração da busca por sentido lida pelo Worker (/sentido/config.json).

    uso: como cada norma é consultada (consultas/uso-normas.csv): "norma" (resultado é a
    norma inteira), "dispositivo" (resultado é o dispositivo; normas gerais) ou "ambos".
    ambito: expressões do tema da norma, de consultas/ambitos.json mais as da planilha.
    sinonimos: consultas/sinonimos.json (equivalências: mesmo valor semântico, nos dois sentidos).
    hierarquia: consultas/hierarquia.json (termo geral → específicos, relacionados e exceções).
    grupo: tipo da norma para a ordem dos primeiros lugares (grupo_da_norma); ausente = "outra".
    tags: expressões e pesos de cada tag por norma (scripts/pesos_tags.py).
    """
    consultas = RAIZ / 'consultas'
    ambitos = json.loads((consultas / 'ambitos.json').read_text(encoding='utf-8'))['ambitos']
    sinonimos = json.loads((consultas / 'sinonimos.json').read_text(encoding='utf-8'))['sinonimos']
    hierarquia = json.loads((consultas / 'hierarquia.json').read_text(encoding='utf-8'))
    normas = {}
    with open(consultas / 'uso-normas.csv', encoding='utf-8-sig', newline='') as f:
        for linha in csv.DictReader(f, delimiter=';'):
            uso = linha['uso'].strip().lower()
            if uso not in USOS:
                raise SystemExit(f"uso-normas.csv: uso inválido {uso!r} em {linha['slug']} (use norma, dispositivo ou ambos)")
            extra = [p.strip() for p in linha['ambito'].split('|') if p.strip()]
            normas[linha['slug']] = {'uso': uso, 'ambito': list(dict.fromkeys(ambitos.get(linha['slug'], []) + extra))}
    for slug, expr in ambitos.items():  # setorial que ainda não está na planilha
        normas.setdefault(slug, {'uso': 'norma', 'ambito': expr})
    for arquivo in sorted((RAIZ / 'normas').glob('*.md')):
        grupo = grupo_da_norma(arquivo)
        if grupo != 'outra':
            normas.setdefault(arquivo.stem, {'uso': 'ambos', 'ambito': []})['grupo'] = grupo
    formas, amplas = pesos_tags.ler_formas(RAIZ), pesos_tags.ler_amplas(RAIZ)
    pesos, sumula = pesos_tags.calcular_com_sumula(pesos_tags.ler_normas(RAIZ), formas)
    tags = {t: {'formas': [t.replace('-', ' '), *formas.get(t, [])], 'pesos': p, 'sumula': sumula[t], **({'ampla': True} if t in amplas else {})}
            for t, p in pesos.items()}
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps({'normas': normas, 'auxiliares': sorted(f.stem for f in (RAIZ / 'normas' / 'auxiliares').glob('*.md')), 'sinonimos': sinonimos, 'hierarquia': hierarquia, 'tags': tags, 'vocabulario': vocabulario(normas, sinonimos, hierarquia, consultas)}, ensure_ascii=False), encoding='utf-8')


def main():
    saida = Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ / '_biblioteca').resolve()
    if saida.exists():
        shutil.rmtree(saida)
    saida.mkdir(parents=True)
    pagina = RAIZ / 'site' / 'biblioteca.html'
    shutil.copy(pagina, saida / 'index.html')
    shutil.copy(pagina, saida / 'biblioteca.html')
    subprocess.run([sys.executable, str(RAIZ / 'scripts' / 'gerar_html.py'), str(saida / 'html')], check=True)
    shutil.copytree(RAIZ / 'normas' / 'anexos' / 'imagens', saida / 'normas' / 'anexos' / 'imagens')
    config_sentido(saida / 'sentido' / 'config.json')
    arquivos = [p for p in saida.rglob('*') if p.is_file()]
    print(f'{len(arquivos)} arquivos em {saida}')


if __name__ == '__main__':
    main()
