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
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
USOS = {'norma', 'dispositivo', 'ambos'}


def config_sentido(destino):
    """Configuração da busca por sentido lida pelo Worker (/sentido/config.json).

    uso: como cada norma é consultada (consultas/uso-normas.csv): "norma" (resultado é a
    norma inteira), "dispositivo" (resultado é o dispositivo; normas gerais) ou "ambos".
    ambito: expressões do tema da norma, de consultas/ambitos.json mais as da planilha.
    sinonimos: consultas/sinonimos.json, os mesmos da busca do site.
    """
    consultas = RAIZ / 'consultas'
    ambitos = json.loads((consultas / 'ambitos.json').read_text(encoding='utf-8'))['ambitos']
    sinonimos = json.loads((consultas / 'sinonimos.json').read_text(encoding='utf-8'))['sinonimos']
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
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps({'normas': normas, 'sinonimos': sinonimos}, ensure_ascii=False), encoding='utf-8')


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
