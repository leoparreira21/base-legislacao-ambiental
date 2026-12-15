"""Converte leis, leis complementares e decretos estaduais pelo texto compilado do portal
Legislação Estadual do Paraná (legislacao.pr.gov.br, Casa Civil), reaproveitando o conversor do SIA.

Por que: o texto do SIA é uma redigitação (às vezes OCR com erros) e não traz as alterações.
O portal traz todas as redações (visualização "Alterado": as anteriores e as revogadas tachadas),
com as anotações "(Redação dada pela Lei ...)", "(Incluído pela ...)", "(Revogado pela ...)".

Uso (na raiz do repositório):
    SIA_CACHE=<pasta> python scripts/conversor_sia/portal.py <arquivo> [<arquivo> ...] [--forcar]
O <arquivo> tem de estar em fila/fila.csv (lei-estadual, lei-complementar-estadual ou decreto-estadual).
Norma que o portal não tem: use o sia.py.

O que faz, além do sia.py:
- texto tachado (redação revogada) fica de fora; o rótulo do dispositivo revogado fica, com #revogado;
- anotações do portal viram `*(Redação dada pela [[lei-estadual-N-AAAA|Lei N de dd/mm/aaaa]])*` e a tag
  de controle (#redacao-alterada, #incluido, #revogado) no dispositivo; as normas alteradoras vão em alterado_por;
- fonte e Notas de transcrição apontam para o portal (codAto).
"""
import html as _html
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sia  # noqa: E402

BASE = 'https://www.legislacao.pr.gov.br/legislacao/'
TIPO_PORTAL = {'lei-estadual': 1, 'lei-complementar-estadual': 3, 'decreto-estadual': 11, 'resolucao-sema': 13, 'resolucao-cema': 13,
               'resolucao-sedest': 13, 'portaria-iap': 14, 'portaria-iat': 14,
               'resolucao-conjunta-sema-iap': 13, 'resolucao-conjunta-sedest-iap': 13, 'portaria-der': 14, 'portaria-aguasparana': 14}
PREF_ANOT = {'lei complementar': 'lei-complementar-estadual', 'lei': 'lei-estadual', 'decreto': 'decreto-estadual'}


def _curl(url, data=None, cj=None):
    a = ['curl', '-s', '-m', '90', '-A', 'Mozilla/5.0 (base-legislacao)']
    if cj:
        a += ['-c', cj, '-b', cj]
    if data:
        a += ['--data', data]
    r = subprocess.run(a + [url], capture_output=True)
    if r.returncode:
        raise RuntimeError(f'curl {r.returncode}: {url}')
    return r.stdout.decode('utf-8', 'replace')


def buscar(pref, num, ano, cod=None):
    """(codAto, html da visualização "Alterado") do ato no portal; None se não achar. Guarda em SIA_CACHE."""
    os.makedirs(sia.CACHE, exist_ok=True)
    f = os.path.join(sia.CACHE, f'portal-{pref}-{num}-{ano}-alterado.html')
    if os.path.exists(f):
        s = open(f, encoding='utf-8').read()
        m = re.search(r'codAto=(\d+)', s[:200])
        return (m.group(1) if m else ''), s
    cj = os.path.join(sia.CACHE, 'portal-cookies.txt')
    _curl(BASE + 'pesquisarAto.do?action=iniciarProcesso&retiraLista=true&site=1', cj=cj)
    r = _curl(BASE + 'pesquisarAto.do?action=listar&opt=r&site=1',
              f'pesquisou=true&opcaoAno=1&opcaoNro=1&optPesquisa=r&site=1&tipoAto={TIPO_PORTAL[pref]}'
              f'&nroAto={num}&anoAto={ano}&tema=0&optTexto=1', cj=cj)
    ids = re.findall(r"exibir\('(\d+)'\)", r)
    if len(ids) != 1:
        ids = [cod] if cod in ids else []   # mais de um ato com o mesmo número/ano: vale o codAto do link da fila
    if len(ids) != 1:
        return None
    s = _curl(BASE + f'pesquisarAto.do?action=exibir&codAto={ids[0]}&codTipoAto=&tipoVisualizacao=alterado', cj=cj)
    if 'labelAto' not in s:
        return None
    marca = ''
    if len(linhas(s)) < 8:   # norma revogada por inteiro: no "Alterado" todo o texto está riscado (descartado como versão antiga); a "Original" traz o texto
        o = _curl(BASE + f'pesquisarAto.do?action=exibir&codAto={ids[0]}&codTipoAto=&tipoVisualizacao=original', cj=cj)
        if len(linhas(o)) > len(linhas(s)) + 3:
            s, marca = o, ' original'
    s = f'<!-- codAto={ids[0]}{marca} -->\n' + s
    open(f, 'w', encoding='utf-8').write(s)
    return ids[0], s


def _c1(t):
    """Caracteres de controle C1 (U+0080 a U+009F) são bytes cp1252 lidos como latin-1: U+0096 → "–"."""
    return re.sub('[\x80-\x9f]', lambda m: m.group(0).encode('latin-1').decode('cp1252', 'replace'), t)


def _txt(h):
    h = re.sub(r'(?i)<br\s*/?>', ' ', h)
    return re.sub(r'\s+', ' ', _c1(_html.unescape(re.sub(r'<[^>]+>', '', h))).replace('\xa0', ' ')).strip()


RE_NOTA = re.compile(r'\((?:Redação dada|Incluíd[oa]|Acrescid[oa]|Revogad[oa]|Suprimid[oa]|Renumerad[oa]|Vetad[oa])[^()]*\)'
                     r'|\(vide [^()]*\)', re.I)


def _bloco(h):
    """Um <p> da visualização "Alterado" (todas as versões) → uma linha do texto em vigor, ou '' se é redação anterior.
    Texto não tachado = em vigor. Tudo tachado + "(Revogado ...)" fora do tachado = revogado (fica o rótulo e as
    anotações). Tudo tachado sem isso = redação anterior, substituída por outro bloco: sai."""
    m = re.search(r'(?is)<b class="labelAto">(.*?)</b>', h)
    rotulo = _txt(m.group(1)) if m else ''
    if rotulo in ('Fecho', 'Fecho:'):   # rótulo do portal, não do ato
        rotulo = ''
    resto = h[m.end():] if m else h
    tachado = ' '.join(_txt(x) for x in re.findall(r'(?is)<strike>(.*?)</strike>', resto))
    livre = _txt(re.sub(r'(?is)<strike>.*?</strike>', ' ', resto))
    notas_livres = RE_NOTA.findall(livre)
    texto_livre = RE_NOTA.sub('', livre).strip()
    if texto_livre:
        return f'{rotulo} {livre}'.strip()
    if not tachado:
        return rotulo
    if any(re.match(r'\((Revogad|Suprimid)', n, re.I) for n in notas_livres):
        notas_tach = [n for n in RE_NOTA.findall(tachado) if not n.lower().startswith('(vide')]
        return ' '.join([rotulo] + notas_tach + notas_livres)
    return ''


def linhas(pagina):
    """Linhas no formato do SIA (um dispositivo por linha), a partir do HTML "Alterado" do portal (só a redação em vigor)."""
    s = pagina
    i = s.find('Exibir Ato')
    s = s[i if i > 0 else 0:]
    s = re.sub(r'(?is)<(script|style).*?</\1>', '', s)
    s = re.sub(r'(?is)<p[^>]*>(.*?)</p>', lambda m: '\n' + _bloco(m.group(1)) + '\n', s)
    s = re.sub(r'(?i)<br\s*/?>|</(div|td|tr|h\d|i|span)>', '\n', s)
    s = _c1(_html.unescape(re.sub(r'<[^>]+>', '', s))).replace('\xa0', ' ')
    out = []
    for l in s.split('\n'):
        l = re.sub(r'\s+', ' ', l).strip()
        if not l:
            continue
        l = re.sub(r'^Súmula:\s*', '', l)
        l = re.sub(r'^((?:Art\.|§)\s*\d+)\s+([ºo°])(?=[\s.\-]|$)', r'\1\2', l)   # "Art. 1 º" → "Art. 1º"
        # "§ 3ºA." / "Art. 4º A." → "§ 3º-A" (dispositivo acrescentado)
        l = re.sub(r'^((?:Art\.|§)\s*\d+\s*[ºo°]?)\s*[-–]?\s*([A-Z])\.(?=\s)', r'\1-\2', l)
        l = re.sub(r'^((?:Art\.|§)\s*\d+[ºo°]?(?:-[A-Z])?\.?|Parágrafo único\.?)\s*\.?\s*', lambda m: m.group(1).rstrip('.') + ('. ' if m.group(1).startswith('Parágrafo') else ' '), l)
        m0 = re.match(r'^((?:Art\.|§)\s*\d+[ºo°]?(?:-[A-Z])?)\s+0\s+(?=[A-ZÁÉÍÓÚ])', l)
        if m0:   # "Art. 1° 0 Artigo": algarismo zero no lugar da letra O
            l = m0.group(1) + ' O ' + l[m0.end():]
            NOTAS.append(f'"{m0.group(1)}" começa com o algarismo "0" no lugar da letra "O" no portal: corrigido para "O".')
        out.append(l)
    ip = next((k for k, l in enumerate(out) if l.startswith('Publicado no Di')), None)
    ini = ip - 1 if ip else next((k for k, l in enumerate(out) if re.match(r'^(Lei|Decreto)\b.*\d{4}$', l)), 0)
    fim = next((k for k, l in enumerate(out) if l.startswith('Este texto n')), len(out))
    out = out[ini:fim]
    # entre parênteses, para o sia.py separar a publicação da ementa que vem logo depois
    return [f'({l})' if l.startswith('Publicado no Di') else l for l in out]


NOTAS = []   # notas de transcrição das correções feitas em linhas()

RE_ANOT = re.compile(r'\((Redação dada|Incluíd[oa]|Acrescid[oa]|Revogad[oa]|Suprimid[oa])\s+pel[oa]\s+'
                     r'(Lei Complementar|Lei|Decreto)\s+(?:n[º°.]\s*)?([\d.]+)\s+de\s+(\d{2})/(\d{2})/(\d{4})\)')
RE_LIGADA = re.compile(r'(?:\(|;\s*)(?:Redação dada|Incluíd[oa]|Acrescid[oa]|Revogad[oa]|Suprimid[oa])\s+pel[oa]\s+\[\[([a-z0-9-]+)[|#\]]')
RE_GRUPO = re.compile(r'(?:\s*' + RE_ANOT.pattern + r')+')


def anotar(md, arquivo):
    """Troca as anotações do portal por marcadores com link e põe a tag de controle no dispositivo."""
    alteradoras = set()
    saida = []
    for linha in md.split('\n'):
        m_id = re.search(r'\{#[^}]+\}', linha)
        grupos = list(RE_GRUPO.finditer(linha)) if m_id else []
        if not grupos:
            saida.append(linha)
            continue
        tags = set()
        for g in reversed(grupos):
            partes = []
            for a in RE_ANOT.finditer(g.group(0)):
                acao, tipo, num, dd, mm, aaaa = a.groups()
                num = num.replace('.', '')
                slug = f'{PREF_ANOT[tipo.lower()]}-{int(num)}-{aaaa}'
                if slug != arquivo:
                    alteradoras.add(slug)
                partes.append(f'{acao} pel{"a" if tipo.startswith("Lei") else "o"} [[{slug}|{tipo} {num} de {dd}/{mm}/{aaaa}]]')
                tags.add('#revogado' if acao.startswith(('Revogad', 'Suprimid')) else
                         '#redacao-alterada' if acao.startswith('Redação') else '#incluido')
            linha = linha[:g.start()].rstrip() + ' *(' + '; '.join(partes) + ')*' + linha[g.end():]
        if '#revogado' in tags:
            tags = {'#revogado'}
        fim = m_id.end()
        linha = linha[:fim] + ' ' + ' '.join(sorted(tags)) + linha[fim:]
        saida.append(re.sub(r'  +', ' ', linha))
    md = '\n'.join(saida)
    # "*(Incluído pela X)* *(Revogado pela Y)*" → "*(Incluído pela X; Revogado pela Y)*"; revogado leva só #revogado
    acao = r'(?:Redação dada|Incluíd[oa]|Acrescid[oa]|Revogad[oa]|Suprimid[oa])'
    par = re.compile(r'\*\((' + acao + r'[^*]*?)\)\*\s*\*\((' + acao + r'[^*]*?)\)\*')
    while par.search(md):
        md = par.sub(r'*(\1; \2)*', md)
    md = '\n'.join(re.sub(r'\s#(?:incluido|redacao-alterada)\b', '', l) if re.search(r'\{#[^}]+\}\s.*#revogado\b', l) else l
                   for l in md.split('\n'))
    # anotações que o parser do sia.py já ligou: "(Revogado pela [[slug|Lei N de ...]])"
    for m in RE_LIGADA.finditer(md):
        if m.group(1) != arquivo:
            alteradoras.add(m.group(1))
    return md, alteradoras


def intertitulos(md, lin):
    """Intertítulo sem número ("PADRÕES DE QUALIDADE DO AR", sem CAPÍTULO/Seção) que o parser colou no fim do
    dispositivo anterior vira cabeçalho antes do artigo seguinte: `### TÍTULO {#subN}` (README, intertítulo sem número)."""
    i0 = next((k for k, l in enumerate(lin) if re.match(r'^Art\.', l)), len(lin))
    cands = [l for l in lin[i0:] if l.isupper() and len(l) < 160 and not re.match(r'^(Art\.|§|[IVXLC]+ -|CAP[ÍI]TULO|T[ÍI]TULO|SE[ÇC][ÃA]O|SUBSE|PAL[ÁA]CIO|CURITIBA)', l)]
    if not cands:
        return md, []
    nivel = '####' if re.search(r'^### CAP', md, re.M) else '###'
    linhas_md = md.split('\n')
    feitos = []
    n = 0
    for h in cands:
        k = next((k for k, l in enumerate(linhas_md) if '{#' in l and l.rstrip().endswith(' ' + h)), None)
        if k is None:
            continue
        linhas_md[k] = linhas_md[k].rstrip()[:-len(h)].rstrip()
        j = next((j for j in range(k + 1, len(linhas_md)) if linhas_md[j].startswith('###### Art.')), None)
        if j is None:
            linhas_md[k] += ' ' + h
            continue
        n += 1
        linhas_md[j:j] = [f'{nivel} {h} {{#sub{n}}}', '']
        feitos.append(h)
    return '\n'.join(linhas_md), feitos


def converter(item, forcar=False):
    arquivo = item['arquivo']
    pref, num, ano = re.match(r'^(.*)-(\d+)-(\d{4})$', arquivo).groups()
    mc = re.search(r'codAto=(\d+)', item.get('link', ''))
    achou = buscar(pref, num, ano, mc.group(1) if mc else None)
    if not achou:
        print(f'{arquivo}: não achei no portal (use o sia.py)')
        return None
    cod, pagina = achou
    NOTAS.clear()
    lin = linhas(pagina)
    c_sia = sia.campos(sia.baixar(item['link'])) if 'Codigo=' in item.get('link', '') else {}
    mpub = re.search(r'Publicado no Diário Oficial n[o°º]?\.?\s*(\d+)\s+de\s+(\d+) de (\w+) de (\d{4})', '\n'.join(lin))
    meses = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
    data_pub = ''
    if mpub and mpub.group(3).lower() in meses:
        data_pub = f'{int(mpub.group(2)):02d}/{meses.index(mpub.group(3).lower()) + 1:02d}/{mpub.group(4)}'
    mdata = re.search(r'^\D*\d+\s*-\s*(\d+) de (\w+) de (\d{4})', lin[0]) if lin else None
    data = ''
    if mdata and mdata.group(2).lower() in meses:
        data = f'{int(mdata.group(1)):02d}/{meses.index(mdata.group(2).lower()) + 1:02d}/{mdata.group(3)}'
    campos = {'ato': sia.ROTULO.get(pref, ''), 'numero': num, 'ano': ano,
              'data': data or c_sia.get('data', ''), 'data_pub': data_pub or c_sia.get('data_pub', ''),
              'ementa_sia': c_sia.get('ementa_sia', ''), 'linhas': lin, 'obs': c_sia.get('obs', '')}
    orig_campos, orig_baixar = sia.campos, sia.baixar
    sia.campos = lambda _p: campos
    sia.baixar = lambda _l: ''
    try:
        rev = sia.converter(item, forcar)
    finally:
        sia.campos, sia.baixar = orig_campos, orig_baixar
    if rev is None:
        return None
    destino = os.path.join(sia.RAIZ, 'normas', f'{arquivo}.md')
    md = open(destino, encoding='utf-8').read()
    md, alteradoras = anotar(md, arquivo)
    if NOTAS:
        md = md.rstrip('\n') + '\n' + ''.join(f'- {n}\n' for n in NOTAS)
    md, its = intertitulos(md, lin)
    if its:
        md = md.rstrip('\n') + f'\n- Intertítulos sem número no original ({len(its)}) viraram cabeçalhos `subN` antes do artigo que encabeçam: ' + '; '.join(f'"{h}"' for h in its) + '.\n'
        m = re.search(r'^- (\d+) parágrafo\(s\) sem marcador.*\n', md, re.M)
        if m and int(m.group(1)) == len(its):   # os únicos "sem marcador" eram os intertítulos
            md = md[:m.start()] + md[m.end():]
    url = f'https://www.legislacao.pr.gov.br/legislacao/pesquisarAto.do?action=exibir&codAto={cod}&tipoVisualizacao=alterado'
    md = re.sub(r'^fonte: .*$', 'fonte: ' + sia.yq(
        f'Portal Legislação Estadual do Paraná (legislacao.pr.gov.br, codAto={cod}), texto compilado a partir da visualização "Alterado"; '
        'o portal diz: "Este texto não substitui o publicado no Diário Oficial do Estado"'), md, count=1, flags=re.M)
    md = re.sub(r'^Fonte: SIA .*$',
                f'Fonte: portal Legislação Estadual do Paraná, Casa Civil ({url}), visualização "Alterado" '
                '(todas as redações; a base guarda só a em vigor: as anteriores, tachadas no portal, não foram transcritas). '
                f'O portal diz: "Este texto não substitui o publicado no Diário Oficial do Estado". '
                + (f'Cadastro no SIA: {item["link"]}.' if 'Codigo=' in item.get('link', '') else ''), md, count=1, flags=re.M)
    if re.match(r'<!-- codAto=\d+ original', pagina[:60]):
        md = md.replace('visualização "Alterado" (todas as redações; a base guarda só a em vigor: as anteriores, tachadas no portal, não foram transcritas)',
                        'visualização "Original" (norma revogada por inteiro: no "Alterado" todo o texto vem riscado; o texto é o da publicação original)')
        md = md.replace('texto compilado a partir da visualização \\"Alterado\\"', 'texto da visualização \\"Original\\" (norma revogada por inteiro)')
        md = md.replace('tipoVisualizacao=alterado', 'tipoVisualizacao=original')
    md = md.replace('- Convertido automaticamente pelo `scripts/conversor_sia/sia.py`',
                    '- Convertido automaticamente pelo `scripts/conversor_sia/portal.py` (texto do portal, parser do `sia.py`)')
    md = md.replace('- Título no SIA: ', '- Título no portal: ')
    md = re.sub(r'^- Indicação de publicação no SIA, antes do preâmbulo: .*\n', '', md, flags=re.M)
    md = md.replace('(sem ementa no texto; ementa do cadastro do SIA)', '(sem súmula no portal; ementa do cadastro do SIA)')
    if alteradoras:
        # o sia.py lê "(Revogado pela Lei X)" como se esta norma revogasse a X: desfaz
        m = re.search(r'^revoga: (\[.*\])$', md, re.M)
        sobra = set(re.findall(r'\[\[([^\]|#]+)', m.group(1))) - alteradoras
        md = md[:m.start()] + f'revoga: {sia.fm_list(sobra)}' + md[m.end():]
        md = re.sub(r'^- Revoga, segundo o próprio texto: .*\n', '', md, flags=re.M)
        if not sobra and '- Sem observações no cadastro do SIA.' not in md:
            md = md.replace('Observação do conversor (não é texto normativo):\n\n## Notas', 'Observação do conversor (não é texto normativo):\n\n- Sem observações no cadastro do SIA.\n\n## Notas')
        rev[:] = [x for x in rev if not x.startswith('revoga ')]
        m = re.search(r'^alterado_por: (\[.*\])$', md, re.M)
        atuais = set(re.findall(r'\[\[([^\]|#]+)', m.group(1)))
        novo = sia.fm_list(atuais | alteradoras)
        md = md[:m.start()] + f'alterado_por: {novo}' + md[m.end():]
        md = re.sub(r'^situacao: vigente$', 'situacao: vigente\ntexto: "compilado conforme as anotações do portal Legislação Estadual do Paraná; '
                    'sem as redações anteriores e sem o texto dos dispositivos revogados"', md, count=1, flags=re.M)
        rev.append('alterada por ' + ', '.join(sorted(alteradoras)) + ' (anotações do portal): conferir reciprocidade nas que estão na base')
    cita = set(re.findall(r'\[\[([a-z0-9-]+)[#|\]]', md.split('\n---\n', 1)[1] if '\n---\n' in md else md)) - {arquivo}
    md = re.sub(r'^cita: .*$', 'cita: ' + sia.fm_list(cita), md, count=1, flags=re.M)
    open(destino, 'w', encoding='utf-8').write(md)
    return rev


if __name__ == '__main__':
    args = sys.argv[1:]
    forcar = '--forcar' in args
    args = [a for a in args if a != '--forcar']
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    for a in args:
        if a not in fila:
            print(f'{a}: não está na fila')
            continue
        rv = converter(fila[a], forcar)
        if rv is not None:
            print(f'== {a}')
            for x in rv:
                print('  ' + x)
