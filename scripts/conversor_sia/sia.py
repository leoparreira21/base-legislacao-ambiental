#!/usr/bin/env python3
"""Conversor do SIA (Sistema de Informações Ambientais do PR, celepar7.pr.gov.br/sia) para o padrão da base.

O SIA guarda o texto integral dos atos (Portarias IAP/IAT, Resoluções SEMA, Portarias SUDERHSA...) digitado
em HTML, numa página por ato (form_cons_ato1.asp?Codigo=N). Este script:
  1. baixa a página (cache em $SIA_CACHE, padrão ~/.cache/sia);
  2. separa os campos (ato, número, datas, ementa, documento, observação);
  3. divide o documento em título, ementa, preâmbulo, considerandos, corpo, fecho e assinaturas;
  4. passa o corpo pelo parser do conversor do Planalto (scripts/conversor_planalto/conv.py), que dá os IDs LexML;
  5. liga as normas citadas (estaduais e federais, decidindo "Lei nº X" pelo número e ano);
  6. grava normas/<arquivo>.md e um relatório de conferência (pontos a revisar) em $SIA_CACHE/<arquivo>.log.txt.

Uso:
  python scripts/conversor_sia/sia.py <arquivo-da-fila> [...]     # lê link e dados de fila/fila.csv
  python scripts/conversor_sia/sia.py --lote N [--prioridade P]   # converte as N primeiras pendentes do SIA
  opções: --forcar (sobrescreve arquivo existente), --so-baixar (preenche o cache sem converter)

O resultado é um RASCUNHO: as tags e a seção "Relação com outras normas" saem automáticas e precisam de revisão,
e o texto do SIA é uma redigitação (não é a publicação oficial; conferir com o DIOE quando houver link).
Depois de converter: python scripts/validar.py e revisão do relatório.
"""
from pathlib import Path

import csv, html, os, re, sys, collections, unicodedata, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(RAIZ, 'scripts'))
from numeracao_titulos import formatar_numero  # noqa: E402
sys.path.insert(0, os.path.join(RAIZ, 'scripts', 'conversor_planalto'))
from conv import Parser, Render, split_annot  # noqa: E402

CACHE = os.environ.get('SIA_CACHE', os.path.expanduser('~/.cache/sia'))
FILA = os.path.join(RAIZ, 'fila', 'fila.csv')
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro',
         'novembro', 'dezembro']
RE_MES = '|'.join(MESES) + '|marco'

ORGAO = {
    'portaria-iap': 'Instituto Ambiental do Paraná – IAP (atual Instituto Água e Terra – IAT)',
    'portaria-iat': 'Instituto Água e Terra – IAT',
    'resolucao-sema': 'Secretaria de Estado do Meio Ambiente e Recursos Hídricos – SEMA/PR',
    'resolucao-cema': 'Conselho Estadual do Meio Ambiente – CEMA/PR',
    'resolucao-sedest': 'Secretaria de Estado do Desenvolvimento Sustentável e do Turismo – SEDEST',
    'resolucao-conjunta-sema-iap': 'Secretaria de Estado do Meio Ambiente e Recursos Hídricos – SEMA e Instituto Ambiental do Paraná – IAP (atual IAT)',
    'resolucao-conjunta-sedest-iap': 'Secretaria de Estado do Desenvolvimento Sustentável e do Turismo – SEDEST e Instituto Ambiental do Paraná – IAP (atual IAT)',
    'portaria-der': 'Departamento de Estradas de Rodagem do Estado do Paraná – DER/PR',
    'portaria-aguasparana': 'Instituto das Águas do Paraná – AGUASPARANÁ (sucedido pelo IAT)',
    'portaria-suderhsa': 'Superintendência de Desenvolvimento de Recursos Hídricos e Saneamento Ambiental – SUDERHSA (sucedida pelo Instituto das Águas do Paraná e, depois, pelo IAT)',
    'portaria-surehma': 'Superintendência dos Recursos Hídricos e Meio Ambiente – SUREHMA (sucedida pelo IAP)',
    'decreto-estadual': 'Governo do Estado do Paraná',
    'resolucao-conama': 'Conselho Nacional do Meio Ambiente – CONAMA',
    'lei-estadual': 'Assembleia Legislativa do Estado do Paraná',
    'lei-complementar-estadual': 'Assembleia Legislativa do Estado do Paraná',
}
TIPO = {'resolucao-conama': 'resolucao', 'resolucao-conjunta-sema-iap': 'resolucao', 'resolucao-conjunta-sedest-iap': 'resolucao', 'portaria-der': 'portaria', 'portaria-aguasparana': 'portaria', 'portaria-iap': 'portaria', 'portaria-iat': 'portaria', 'resolucao-sema': 'resolucao', 'resolucao-cema': 'resolucao', 'resolucao-sedest': 'resolucao', 'portaria-suderhsa': 'portaria',
        'portaria-surehma': 'portaria', 'decreto-estadual': 'decreto', 'lei-estadual': 'lei',
        'lei-complementar-estadual': 'lei-complementar'}
FEDERAL = {'resolucao-conama'}  # atos federais que o SIA também guarda
ROTULO = {'resolucao-conama': 'Resolução CONAMA', 'resolucao-conjunta-sema-iap': 'Resolução Conjunta SEMA/IAP', 'resolucao-conjunta-sedest-iap': 'Resolução Conjunta SEDEST/IAP', 'portaria-der': 'Portaria DER', 'portaria-aguasparana': 'Portaria AGUASPARANÁ', 'portaria-iap': 'Portaria IAP', 'portaria-iat': 'Portaria IAT', 'resolucao-sema': 'Resolução SEMA', 'resolucao-cema': 'Resolução CEMA', 'resolucao-sedest': 'Resolução SEDEST',
          'portaria-suderhsa': 'Portaria SUDERHSA', 'portaria-surehma': 'Portaria SUREHMA',
          'decreto-estadual': 'Decreto Estadual', 'lei-estadual': 'Lei Estadual',
          'lei-complementar-estadual': 'Lei Complementar Estadual'}


# ------------------------------------------------------------------ download e campos
def baixar(link):
    m = re.search(r'Codigo=(\d+)', link)
    if not m:
        raise ValueError(f'link sem Codigo=: {link}')
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, f'sia-{m.group(1)}.html')
    if not os.path.exists(f):
        req = urllib.request.Request(link, headers={'User-Agent': 'Mozilla/5.0 (base-legislacao)'})
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
    else:
        with open(f, 'rb') as entrada:
            raw = entrada.read()
    try:
        pagina = raw.decode('utf-8')
    except UnicodeDecodeError:
        pagina = raw.decode('cp1252', errors='replace')
    if not campos(pagina)['linhas']:
        raise ValueError(f'SIA {m.group(1)} sem texto no campo Documento (verifique a resposta e o cache {f})')
    if not os.path.exists(f):
        with open(f, 'wb') as saida:
            saida.write(raw)
    return pagina


def _limpa(cel):
    cel = re.sub(r'(?i)<br\s*/?>', '\n', cel)
    cel = re.sub(r'(?is)</p\s*>', '\n', cel)
    # O SIA deixa comparadores de tabelas sem escape, como "< 8".
    cel = re.sub(r'<(?=[\s=\d])', '&lt;', cel)
    cel = re.sub(r'<[^>]+>', '', cel)
    cel = html.unescape(cel).replace('\xa0', ' ').replace('\r', '')
    return cel


def campos(pagina):
    tds = [_limpa(c) for c in re.findall(r'(?is)<td[^>]*>(.*?)</td>', pagina)]
    out = {}
    for i, c in enumerate(tds[:-1]):
        k = c.strip()
        if k.endswith(':') and len(k) < 30:
            out[k[:-1].strip()] = tds[i + 1]
    linhas = [re.sub(r'[ \t]+', ' ', l).strip() for l in out.get('Documento', '').split('\n')]
    linhas = [l for l in linhas if l]
    return {
        'ato': out.get('Ato Legal', '').strip(), 'numero': out.get('Nº Ato', '').strip(), 'ano': out.get('Ano', '').strip(),
        'data': out.get('Data', '').strip(), 'data_pub': out.get('Data Publicação', '').strip(),
        'ementa_sia': re.sub(r'\s+', ' ', out.get('Ementa', '')).strip(), 'linhas': linhas,
        'obs': re.sub(r'\s+', ' ', out.get('Observação', '')).strip(),
    }


def iso(d):
    m = re.match(r'(\d{1,2})/(\d{1,2})/(\d{4})', d or '')
    if not m or m.group(3) == '1900':
        return ''
    return f'{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}'


def data_extenso(d):
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', d)
    dia = int(m.group(3))
    return f'{"1º" if dia == 1 else dia} de {MESES[int(m.group(2)) - 1]} de {m.group(1)}'


# ------------------------------------------------------------------ links
FED_LEI = [(1934, 1), (1965, 4771), (1973, 5869), (1979, 6766), (1981, 6938), (1988, 7661), (1991, 8171), (1994, 8847), (1998, 9605),
           (2000, 9985), (2006, 11428), (2010, 12305), (2012, 12651), (2016, 13303), (2021, 14133), (2025, 15190), (2027, 15400)]
PR_LEI = [(1950, 1), (1953, 1292), (1972, 6316), (1979, 7109), (1984, 8014), (1992, 10066), (1995, 11054), (1999, 12726), (2002, 13448), (2006, 15001), (2009, 16346),
          (2014, 18295), (2019, 20070), (2024, 22252), (2025, 22830), (2027, 23500)]

FED_LC = [(1967, 1), (1990, 64), (2000, 101), (2006, 123), (2011, 140), (2017, 160), (2023, 198), (2027, 215)]


def _interp(tab, ano):
    for (a1, n1), (a2, n2) in zip(tab, tab[1:]):
        if a1 <= ano <= a2:
            return n1 + (n2 - n1) * (ano - a1) / max(1, a2 - a1)
    return tab[-1][1]


def esfera_lei(num, ano):
    """'Lei nº X/ano' sem qualificação: estadual (PR) ou federal, pela proximidade da numeração esperada no ano."""
    f, e = _interp(FED_LEI, ano), _interp(PR_LEI, ano)
    return 'federal' if abs(num - f) < abs(num - e) else 'estadual'


DATA = (r'(?:\s*,?\s*(?:datad[ao]\s+)?(?:de\s+)?\d{1,2}\s*[º°o]?\s*(?:de\s+)?,?\s*(?:' + RE_MES + r')\s*(?:de\s+)?(?P<ano>\d{4}|\d\.\d{3})(?!\d)'
        r'|\s*,?\s*(?:datad[ao]\s+)?(?:de\s+)?\d{1,2}[./]\d{1,2}[./]\s*(?P<ano3>\d{4}|\d{2})(?!\d)'
        r'|\s*/\s*(?P<ano2>\d{4}|\d{2})(?!\d)'
        r'|\s*,?\s*de\s+(?P<ano4>\d{4})(?!\d))')
RE_CIT = re.compile(
    r'(?P<tipo>Lei Complementar|Lei|Decreto\s?-?\s?Lei|Decreto|Resolu[çc][ãa]o|Portaria|Instru[çc][ãa]o Normativa)'
    r'(?P<qual>(?:\s+Conjunta)?(?:\s+(?:Estadual|Federal|CONAMA|SEMA|CEMA/PR|CEMA|CERH|SEDEST|IAP/GP|IAP|IAT|SUDERHSA|SUREHMA|IBAMA|ICMBio|MMA|'
    r'SEMA/IAP|IAP/SEMA|SEMA/IAP/IBAMA))*)'
    r'\s*(?:n[º°o]s?\.?\s*|N[º°o]\.?\s*|n\.[º°o]\.?\s*|nº\s*)?(?P<num>\d{1,3}(?:\.\s?\d{3})+|\d{1,5})(?![\d.]\d)'
    r'(?P<data>(?:\s*/(?:IAP|IAT)\b)?' + DATA + r')?', re.I)

QUAL_PREF = {'conama': 'resolucao-conama', 'sema': 'resolucao-sema', 'cema': 'resolucao-cema', 'cerh': 'resolucao-cerh',
             'sedest': 'resolucao-sedest'}


def alvo_citacao(m, tipo_proprio):
    tipo = m.group('tipo').lower().replace('ç', 'c').replace('ã', 'a')
    if re.fullmatch(r'decreto\s?-?\s?lei', tipo):
        tipo = 'decreto-lei'
    qual = (m.group('qual') or '').strip().lower()
    num = int(re.sub(r'\D', '', m.group('num')))
    ano = m.group('ano') or m.group('ano2') or m.group('ano3') or m.group('ano4')
    if not ano:
        return None
    ano = int(ano.replace('.', ''))
    if ano < 100:
        ano += 1900 if ano > 30 else 2000
    if ano < 1900 or ano > 2030 or num == 0:
        return None
    if 'conjunta' in qual:
        return None
    if tipo == 'lei complementar':
        if 'federal' in qual or 'estadual' in qual:
            pref = 'lei-complementar-federal' if 'federal' in qual else 'lei-complementar-estadual'
        else:   # sem qualificação: federal só se o número estiver perto da numeração federal do ano
            pref = 'lei-complementar-federal' if abs(num - _interp(FED_LC, ano)) <= 5 else 'lei-complementar-estadual'
    elif tipo == 'lei':
        if 'federal' in qual:
            pref = 'lei-federal'
        elif 'estadual' in qual:
            pref = 'lei-estadual'
        else:
            pref = 'lei-' + ('federal' if ano < 1946 else esfera_lei(num, ano))
    elif tipo == 'decreto-lei':
        pref = 'decreto-lei-federal'
    elif tipo == 'decreto':
        # sem qualificação: estadual, salvo numeração federal (de 1964 em diante os decretos federais passam de 50.000;
        # os estaduais do PR ficaram abaixo disso até os anos 2000)
        pref = 'decreto-federal' if 'federal' in qual or ('estadual' not in qual and num >= 50000 and ano >= 1964) else 'decreto-estadual'
    elif tipo == 'resolucao':
        q = 'cema' if qual == 'cema/pr' else (qual.split()[0] if qual else '')
        pref = QUAL_PREF.get(q.split('/')[0]) if '/' not in q else None
    elif tipo == 'portaria':
        if qual == 'iap/gp' or ('iap' in qual and '/' not in qual):
            pref = 'portaria-iat' if ano >= 2020 else 'portaria-iap'
        elif 'iat' in qual:
            pref = 'portaria-iat'
        elif 'suderhsa' in qual:
            pref = 'portaria-suderhsa'
        elif 'ibama' in qual:
            pref = 'portaria-ibama'
        elif not qual and tipo_proprio in ('portaria-iap', 'portaria-iat'):
            pref = 'portaria-iat' if ano >= 2020 else 'portaria-iap'
        else:
            pref = None
    elif tipo == 'instrucao normativa':
        pref = 'instrucao-normativa-iat' if ('iat' in qual or 'iap' in qual) else ('instrucao-normativa-ibama' if 'ibama' in qual else None)
    else:
        pref = None
    return f'{pref}-{num}-{ano}' if pref else None


def ligar(t, proprio, tipo_proprio, citadas):
    partes = re.split(r'(\[\[.*?\]\])', t)
    out = []
    for p in partes:
        if p.startswith('[['):
            out.append(p)
            continue
        def rep(m, p=p):
            if re.search(r'Projeto\s+de\s*$', p[:m.start()]):   # "Projeto de Lei nº 531/06" não é lei
                return m.group(0)
            sl = alvo_citacao(m, tipo_proprio)
            if not sl or sl == proprio:
                return m.group(0)
            citadas.add(sl)
            txt = m.group(0).rstrip(' ,;.')
            return f'[[{sl}|{txt}]]' + m.group(0)[len(txt):]
        out.append(RE_CIT.sub(rep, p))
    return ''.join(out)


# ------------------------------------------------------------------ divisão do documento
RE_TITULO = re.compile(r'^(PORTARIA|RESOLU|DECRETO|LEI|INSTRU)', re.I)
RE_PREAMB = re.compile(r'\b(no uso d|usando d|nos termos d|com fundamento n|tendo em vista o dispost|'
                       r'considerando o que (disp|consta))|^(O|A)\s+(DIRETOR|Diretor|SECRET|Secret|GOVERNADOR|Governador|PRESIDENTE|Presidente|'
                       r'SUPERINTENDENTE|Superintendente|CONSELHO|Conselho|ASSEMBL)', re.I)
RE_CONS = re.compile(r'^(?:Considerando\b|[-\uf0b7]\s+Considerando\b|[•·ü]\s+|v\s+CONSIDERANDO\b|§\s+[AO]\s+Resolução\b)', re.I)
RE_RESOLVE = re.compile(r'^(R\s?E\s?S\s?O\s?L\s?V\s?E|D\s?E\s?C\s?R\s?E\s?T\s?A|DETERMINA|PORTARIA|RESOLVEM?)\s*[:.]?\s*$', re.I)
RE_RESOLVE_INI = re.compile(r'^(RESOLVE|DECRETA|DETERMINA)\s*[:.]?\s*', re.I)
RE_DIVISAO = re.compile(r'^(CAP[ÍI]TULO|T[ÍI]TULO|SE[ÇC][ÃA]O)\s+[IVXLC\d]+\b')   # 1º capítulo logo após o preâmbulo
RE_ART_ANY = re.compile(r'^(Art(igo)?\.?(?:[º°])?\s*(?:[–—-]\s*)?\d+)', re.I)
RE_FECHO = re.compile(r'^(Curitiba|Gabinete|Pal[áa]cio|Sala|Dado|Dada|Publique|Registre|Cumpra)', re.I)
RE_MARC = re.compile(r'^(Art\.|Artigo|§|Par[áa]grafo|[IVXLC]+\s*[-–—)]|[a-z]\)|\d+[.)-])')
ORDINAL_PAR = {'primeiro': 1, 'segundo': 2, 'terceiro': 3, 'quarto': 4, 'quinto': 5, 'sexto': 6, 'sétimo': 7, 'setimo': 7,
               'oitavo': 8, 'nono': 9, 'décimo': 10, 'decimo': 10}
ORDINAL_PAR.update({
    f'{dezena} {unidade}': 10 + numero
    for dezena in ('décimo', 'decimo') for unidade, numero in ORDINAL_PAR.items() if numero < 10
})
RE_ORDINAL_PAR = re.compile(r'^Par[áa]grafo\s+(' +
                            '|'.join(sorted(ORDINAL_PAR, key=len, reverse=True)) +
                            r')\b\s*[-–—:.]?\s*', re.I)


def dividir(linhas):
    ln, notas = [], []
    for linha in linhas:
        if re.fullmatch(r'(?:Continuação|Cont\.) (?:da )?Portaria\s+.{1,180}(?:fl\.?\s*\d+\.?|\.{4,})', linha, re.I):
            notas.append(f'Linha do SIA omitida por ser cabeçalho de página: "{linha}".')
        else:
            ln.append(linha)
    titulo = ''
    if len(ln) >= 2 and ln[0].upper() == 'INSTITUTO ÁGUA E TERRA' and RE_TITULO.match(ln[1]):
        notas.append('Linha do SIA identificando o órgão na epígrafe: "' + ln.pop(0) + '".')
    if ln and RE_TITULO.match(ln[0]) and not RE_ART_ANY.match(ln[0]):
        titulo = ln.pop(0)
    # preâmbulo: primeira linha com "no uso das atribuições"/"O Diretor..." antes do primeiro Considerando/Art.
    ip = None
    for i, l in enumerate(ln):
        if RE_ART_ANY.match(l) or RE_CONS.match(l) or RE_RESOLVE.match(l):
            break
        if RE_PREAMB.search(l):
            ip = i
            break
    ementa_txt = []
    preambulo = []
    if ip is not None:
        ementa_txt = ln[:ip]
        k = ip
        while k < len(ln) and not (RE_CONS.match(ln[k]) or RE_RESOLVE.match(ln[k]) or RE_ART_ANY.match(ln[k])
                                   or (k > ip and (RE_RESOLVE_INI.match(ln[k]) or RE_DIVISAO.match(ln[k])))):
            preambulo.append(ln[k])
            k += 1
            if re.search(r'\bRESOLVE\s*:\s*$', preambulo[-1], re.I):
                break
        ln = ln[k:]
        if preambulo and (final := re.search(r'\bRESOLVE\s*:\s*$', preambulo[-1], re.I)):
            preambulo[-1] = preambulo[-1][:final.start()].rstrip()
            ln.insert(0, final[0].strip())
    else:
        k = 0
        while k < len(ln) and not (RE_CONS.match(ln[k]) or RE_RESOLVE.match(ln[k]) or RE_ART_ANY.match(ln[k])):
            k += 1
        ementa_txt, ln = ln[:k], ln[k:]
    cons = []
    while ln and not RE_RESOLVE.match(ln[0]) and not RE_ART_ANY.match(ln[0]) and not RE_RESOLVE_INI.match(ln[0]) \
            and not RE_DIVISAO.match(ln[0]):
        l = ln.pop(0)
        if RE_CONS.match(l) or not cons:
            cons.append(l)
        else:
            cons[-1] += ' ' + l
    # "Considerando ... RESOLVE:" na mesma linha
    resolve = ''
    if cons:
        mm = re.search(r'\s*\b(RESOLVE|DECRETA)\s*:?\s*$', cons[-1])
        if mm:
            resolve = mm.group(1) + ':'
            cons[-1] = cons[-1][:mm.start()].rstrip()
    if ln and RE_RESOLVE.match(ln[0]):
        resolve = ln.pop(0)
    elif ln and RE_RESOLVE_INI.match(ln[0]) and ':' in RE_RESOLVE_INI.match(ln[0]).group(0) and not RE_ART_ANY.match(ln[0]):
        mm = RE_RESOLVE_INI.match(ln[0])
        resolve = mm.group(0).strip()
        ln[0] = ln[0][mm.end():]
    if preambulo and not resolve:
        final = re.search(r'\bRESOLVE\s*:\s*$', preambulo[-1])
        if final:
            resolve = final.group().strip()
            preambulo[-1] = preambulo[-1][:final.start()].rstrip()
    # cauda: fecho ("Curitiba, ...", "Palácio ...") e assinaturas; depois delas pode vir um anexo com artigos
    # (Regulamento, Regimento) aprovado pelo ato
    i_art = next((i for i, l in enumerate(ln) if RE_ART_ANY.match(l)), 0)
    i_fecho = next((i for i, l in enumerate(ln) if i > i_art and
                    re.match(r'^(Curitiba|Pal[áa]cio|Gabinete|GABINETE DO)\b', l)), None)
    while i_fecho and re.fullmatch(r'(?:Publique|Cumpra|Registre)-se\.?', ln[i_fecho - 1], re.I):
        i_fecho -= 1
    anexo = None
    if i_fecho is not None:
        corpo, resto = ln[:i_fecho], ln[i_fecho:]
        fecho = resto.pop(0)
        i_a1 = next((i for i, l in enumerate(resto) if RE_ART_ANY.match(l)), None)
        if i_a1 is not None:
            ini = next((i for i in range(i_a1, -1, -1) if re.match(r'^(ANEXO|REGULAMENTO|REGIMENTO|ESTATUTO)\b', resto[i], re.I)), None)
            if ini is None:
                ini = i_a1
                while ini > 0 and len(resto[ini - 1]) < 140 and resto[ini - 1].isupper():
                    ini -= 1
            while ini > 0 and re.match(r'^ANEXO\b', resto[ini - 1], re.I):
                ini -= 1
            assin, anexo = resto[:ini], resto[ini:]
        else:
            assin = resto
    else:
        j = len(ln)
        while j > 0:
            l = ln[j - 1]
            curta = len(l) < 140 and not re.search(r'[.;:]$', l) and not RE_MARC.match(l)
            if RE_FECHO.match(l) or curta or re.match(r'^Diretor Presidente do Instituto Ambiental do Paraná\s*\.$', l):
                j -= 1
                continue
            break
        while j < len(ln) and RE_ART_ANY.match(ln[j]):   # não engolir o último artigo inteiro
            j += 1
        if 0 < j < len(ln) and re.search(r'\brevogad[ao]s?\s*$', ln[j - 1], re.I):
            m = RE_CIT.search(ln[j])
            if m and m.start() <= 4:
                j += 1
        corpo, cauda = ln[:j], ln[j:]
        fecho, assin = '', []
        for l in cauda:
            if not fecho and RE_FECHO.match(l):
                fecho = l
            else:
                assin.append(l)
    anexo_titulo, anexo_corpo = '', []
    if anexo:
        k = 0
        tit = []
        while k < len(anexo) and not RE_ART_ANY.match(anexo[k]) and not re.match(r'^(T[ÍI]TULO|CAP[ÍI]TULO|SE[ÇC][ÃA]O)\b', anexo[k], re.I):
            tit.append(anexo[k])
            k += 1
        anexo_titulo, anexo_corpo = ' '.join(tit), anexo[k:]
    return {'titulo': titulo, 'ementa_txt': ' '.join(ementa_txt), 'preambulo': ' '.join(preambulo), 'cons': cons,
            'resolve': resolve, 'corpo': corpo, 'fecho': fecho, 'assin': assin, 'notas': notas,
            'anexo_titulo': anexo_titulo, 'anexo_corpo': anexo_corpo}


def _romano(n):
    r = ''
    for v, sym in ((1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'),
                   (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v:
            r += sym
            n -= v
    return r


def preparar_corpo(corpo, notas):
    out = []
    ext = artigo = sem_art = ali_ponto = inc_ponto = juntas = ult_art = par_var = 0
    quebrado = []
    for l in corpo:
        if re.match(r'^Art\.[º°]\s*(?=\d)', l, re.I):
            l = re.sub(r'^Art\.[º°]\s*', 'Art. ', l, flags=re.I)
            notas.append('O ordinal deslocado para depois de “Art.” foi retirado do rótulo.')
        l, ajustou_paragrafo = re.subn(r'^§[º°]\s*(\d+)\.?\s*', r'§ \1º ', l)
        if ajustou_paragrafo:
            nota_paragrafo = 'O ordinal deslocado para depois do símbolo de parágrafo foi recolocado após o número.'
            if nota_paragrafo not in notas:
                notas.append(nota_paragrafo)
        l, ajustou_ordinal = re.subn(r'^(Art(?:igo)?\.?\s*[1-9])œ\.?(?:\s*[-–])?\s*', r'\1º ', l, flags=re.I)
        if ajustou_ordinal:
            nota_ordinal = 'O caractere “œ” depois do número de artigo foi tratado como ordinal.'
            if nota_ordinal not in notas:
                notas.append(nota_ordinal)
        m = re.search(r'(?<=[:])\s*(?=[“"]\s*(Art\.|§|CAP[IÍ]TULO|T[IÍ]TULO|SE[ÇC][ÃA]O|Se[çc][ãa]o|[IVXLC]+\s*[-–]))', l)
        if m and m.start() > 10:
            quebrado += [l[:m.start()].rstrip(), l[m.end():]]
        else:
            partes = re.split(r'(?<=;)(?=[a-z]\.\s+)', l) if re.match(r'^[a-z]\.\s+', l) else [l]
            if len(partes) > 1:
                notas.append(f'{len(partes)} alíneas na mesma linha do SIA foram separadas.')
            quebrado.extend(partes)
    limpas = []
    for l in quebrado:
        if re.fullmatch(r'\S*[/\\]\S*\.(docx?|rtf|pdf|odt)\.?', l.strip(), re.I):
            notas.append(f'Linha do SIA com nome de arquivo, sem texto normativo, omitida: "{l.strip()}".')
            continue
        if len(l) < 300 and (re.match(r'^(Ver|Vide)\s+(a\s+|o\s+)?(Lei|Decreto|Resolu|Portaria)', l)
                             or re.match(r'^(A|O)\s+(Lei|Decreto)\b[^.]{0,40}?n[º°]\s*[\d.]+/\d{2,4}\b', l)):
            notas.append(f'Anotação do SIA intercalada no texto, não faz parte do ato, retirada do corpo: "{l.strip()}".')
            continue
        limpas.append(l)
    artigos = [(i, int(m[1])) for i, l in enumerate(limpas)
               if (m := re.match(r'^Art(?:igo)?\.?\s*(\d+)', l, re.I))]
    if [n for _, n in artigos[:10]] == list(range(10, 100, 10)) + [10]:
        for i, _ in artigos[:9]:
            limpas[i] = re.sub(r'^(Art(?:igo)?\.?\s*[1-9])0\b', r'\1º', limpas[i], flags=re.I)
        notas.append('Os nove primeiros artigos aparecem com ordinal grafado como zero, antes do art. 10. A sequência de 1º a 9º foi restabelecida.')
    # nova redação sem aspas: depois de "... com a seguinte redação:", tudo até o próximo artigo do próprio ato
    # vai entre aspas, para virar bloco de citação (alteração de outra norma)
    host = 0
    i = 0
    sem_aspas = 0
    while i < len(limpas):
        ma = re.match(r'^Art\.?\s*(\d+)', limpas[i])
        if ma and int(ma.group(1)) == host + 1:
            host += 1
        if (re.search(r'(seguinte|nova)\s+reda[çc][ãa]o\s*:\s*$', limpas[i], re.I) and i + 1 < len(limpas)
                and not re.match(r'^\s*[“"]', limpas[i + 1])):
            j = i + 1
            while j < len(limpas):
                mj = re.match(r'^Art\.?\s*(\d+)', limpas[j])
                if mj and int(mj.group(1)) == host + 1:
                    break
                j += 1
            if j > i + 1:
                limpas[i + 1] = '“' + limpas[i + 1]
                limpas[j - 1] = limpas[j - 1] + '”'
                sem_aspas += 1
            i = j
            continue
        i += 1
    if sem_aspas:
        notas.append(f'{sem_aspas} nova(s) redação(ões) sem aspas no SIA, depois de "seguinte redação:": o trecho até o artigo seguinte do ato foi tratado como citação.')
    unidas = []
    for l in limpas:   # linha partida no meio da frase (quebra de linha do SIA): começa em minúscula e a anterior não fecha frase
        if unidas and re.match(r'^[a-zà-ú]', l) and not re.match(r'^[a-z]\)|^[a-z]\.\s', l) and not re.search(r'[.;:!?]["”]?$', unidas[-1]):
            unidas[-1] += ' ' + l
            juntas += 1
        else:
            unidas.append(l)
    # A sequência A., B., C. é alfabética; C. isolado pode ser inciso romano.
    marcador_alfabetico = re.compile(r'^([A-Z])\.\s+')
    proxima_letra = None
    ali_maiuscula = 0
    for i, l in enumerate(unidas):
        m = marcador_alfabetico.match(l)
        if (m and m[1] == 'A' and i + 1 < len(unidas)
                and unidas[i + 1].startswith('B. ')):
            proxima_letra = 'A'
        if m and m[1] == proxima_letra:
            proxima_letra = chr(ord(m[1]) + 1)
            l = m[1].lower() + ') ' + l[m.end():]
            ali_maiuscula += 1
        else:
            proxima_letra = None
        l = re.sub(r'^Art\.\s*[–—-]\s*(?=\d)', 'Art. ', l)
        l = re.sub(r'^§\s*(?=Par[áa]grafo\s+[úu]nico\b)', '', l, flags=re.I)
        l = re.sub(r'^Par[áa]grafo\s+(\d+)\s*[º°o]?\s*[.–—:-]?\s*', r'§ \1º ', l, flags=re.I)
        l = re.sub(r'^([IVXLC]+)\)\s+', r'\1 - ', l)
        if re.match(r'^§\s*[úu]nico\b', l, re.I):
            l = re.sub(r'^§\s*[úu]nico\s*[-–—:.]?\s*', 'Parágrafo único - ', l, flags=re.I)
            notas.append('O marcador "§ Único" do SIA foi padronizado como "Parágrafo único".')
        m = re.match(r'^(?:Par[áa]grafo|§)\s*[úu]nico\s*[-–—:.]?\s*', l, re.I)
        if m and not l.startswith('Parágrafo único'):
            l = 'Parágrafo único - ' + l[m.end():]
            par_var += 1
        m = re.match(r'^Par[áa]grafo\s+(\d+)\s*[º°o]?\.?\s*[-–—:.]?\s*', l)
        if m:
            l = f'§ {m.group(1)}º ' + l[m.end():]
            par_var += 1
        m = RE_ORDINAL_PAR.match(l)
        if m:
            n = ORDINAL_PAR[m.group(1).lower()]
            l = f'§ {n}º ' + l[m.end():]
            ext += 1
        m = re.match(r'^Artigo\s+(\d+)\s*([º°o])?\s*[-–—.]?\s*', l, re.I)
        if m:
            l = f'Art. {m.group(1)}º ' + l[m.end():]
            artigo += 1
        m = re.match(r'^Art\s*(\d+)', l)
        if m:
            l = 'Art. ' + l[m.start(1):]
            sem_art += 1
        l = re.sub(r'^(§\s*\d+\s*[º°o]?)\s*[-–—](?![A-Z]{1,2}\s)\s*', r'\1 ', l)   # "§ 3º-A" fica
        mi = re.match(r'^([IVXLCl]+)(?:\.(?!\d)\s*(?=[A-Za-zÀ-ú0-9])|\s+(?=[A-Za-zÀ-ú][a-zà-ú]|a\b))', l)
        if mi and mi.group(1) != 'l' and re.fullmatch(r'M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})', mi.group(1).replace('l', 'I')):
            l = mi.group(1).replace('l', 'I') + ' - ' + l[mi.end():]
            inc_ponto += 1
        if re.match(r'^[a-z]\.\s+\S', l):
            l = l[0] + ') ' + l[2:].lstrip()
            ali_ponto += 1
        mc = re.match(r'^(CAP[ÍI]TULO|T[ÍI]TULO|SE[ÇC][ÃA]O)\s+(\d+)\s*$', l, re.I)
        if mc:   # numeral arábico no título de divisão: o rótulo usa o romano
            rom = _romano(int(mc.group(2)))
            l = f'{mc.group(1)} {rom}'
            notas.append(f'"{mc.group(0).strip()}" grafado com algarismo arábico no SIA: o rótulo usa "{l}".')
        ma = re.match(r'^Art\.\s*(\d+)', l)
        if ma:
            n = int(ma.group(1))
            if n == 1 and ult_art >= 9:   # "Art. 1º" fora de ordem: no SIA, "10"/"12" viraram "1º"
                l = f'Art. {ult_art + 1}' + l[ma.end():]
                notas.append(f'No SIA, o artigo seguinte ao Art. {ult_art} está grafado "Art. 1º" (erro de digitação): o rótulo usa "Art. {ult_art + 1}", pela sequência.')
                n = ult_art + 1
            ult_art = n
        out.append(l)
    if ext:
        notas.append(f'Parágrafos grafados por extenso no SIA ("Parágrafo Primeiro", "Parágrafo Segundo"...) ({ext}): o rótulo usa "§ 1º", "§ 2º"..., e o texto do dispositivo é o publicado.')
    if par_var:
        notas.append(f'Parágrafos grafados "§ único" ou "Parágrafo 1º" no SIA ({par_var}): o rótulo usa "Parágrafo único" e "§ 1º".')
    if artigo:
        notas.append(f'Artigos grafados "Artigo N" no SIA ({artigo}): o rótulo usa "Art. Nº".')
    if inc_ponto:
        notas.append(f'Incisos grafados "I." no SIA ({inc_ponto}): o rótulo usa "inciso I".')
    if juntas:
        notas.append(f'{juntas} linha(s) do SIA partidas no meio da frase foram unidas ao parágrafo anterior.')
    if ali_ponto:
        notas.append(f'Alíneas grafadas "a." no SIA ({ali_ponto}): o rótulo usa "alínea \\"a\\"".')
    if ali_maiuscula:
        notas.append(f'Alíneas grafadas em sequência “A., B., C.” no SIA ({ali_maiuscula}): o rótulo usa letras minúsculas.')
    if sem_art:
        notas.append(f'Artigos grafados "Art N" (sem ponto) no SIA ({sem_art}): o rótulo usa "Art. Nº".')
    return out


# ------------------------------------------------------------------ tags
def _sa(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


def vocab_tags():
    f = os.path.join(RAIZ, 'tags.md')
    out = {}
    for m in re.finditer(r'^\| `#([a-z0-9-]+)` \| (\d+) \|', Path(f).read_text(encoding='utf-8'), re.M):
        out[m.group(1)] = int(m.group(2))
    return out


TAGS_NUNCA = {'anexo-pendente', 'inconstitucional', 'revogado', 'redacao-alterada', 'incluido', 'alteracao', 'prazo', 'ana', 'agua',
              'municipio', 'publicacao', 'poco', 'solo', 'imovel', 'comercio', 'industria', 'transicao', 'pesquisa',
              'transporte', 'convenio', 'recurso-hidrico', 'geologia', 'pastagem', 'tombamento', 'suderhsa'}
# temas que o vocabulário de tags.md não pega pela grafia da norma
REGRAS_TAG = [
    (r'area de protecao ambiental|\bapa\b', ['apa', 'unidade-conservacao']),
    (r'parque estadual|estacao ecologica|reserva biologica|unidade(s)? de conservacao|reserva particular do patrimonio|\brppn\b|floresta estadual|monumento natural|refugio de vida silvestre',
     ['unidade-conservacao']),
    (r'mata atlantica|floresta atlantica', ['mata-atlantica']),
    (r'mananci', ['manancial']),
    (r'unidade territorial de planejamento', ['manancial', 'zoneamento']),
    (r'\bzoneamento\b|\bzonas? (de|residencia|especia)', ['zoneamento']),
    (r'autoriza\w* florest', ['autorizacao-florestal']),
    (r'supress\w* de vegeta|corte raso', ['supressao-vegetacao']),
    (r'reposicao florestal|\bserflor\b', ['reposicao-florestal']),
]


def sugerir_tags(ementa, texto, max_tags=10):
    voc = vocab_tags()
    e, t = _sa(ementa), _sa(texto)
    pont = []
    for tag, uso in voc.items():
        if tag in TAGS_NUNCA or uso < 2 or len(tag) < 4:
            continue
        pal = tag.split('-')
        rx = r'\b' + r'\w{0,4}[\s-]+(?:\w+\s+){0,2}'.join(re.escape(p[:-1] if len(p) > 5 else p) for p in pal) + r'\w{0,4}\b'
        ne, nt = len(re.findall(rx, e)), len(re.findall(rx, t))
        if ne or nt >= 3:
            pont.append((ne * 5 + nt, tag))
    pont.sort(reverse=True)
    out = [t for _, t in pont[:max_tags]]
    for rx, tg in REGRAS_TAG:
        if re.search(rx, e + ' ' + t):
            out += [x for x in tg if x in voc and x not in out]
    return sorted(out)


# ------------------------------------------------------------------ montagem
def relacoes_reciprocas(arquivo):
    rec = {'regulamenta': 'regulamentado_por', 'altera': 'alterado_por', 'revoga': 'revogado_por'}
    extra = collections.defaultdict(set)
    pasta = os.path.join(RAIZ, 'normas')
    for f in os.listdir(pasta):
        if not f.endswith('.md') or f[:-3] == arquivo:
            continue
        head = Path(pasta, f).read_text(encoding='utf-8').split('\n---\n', 1)[0]
        for campo, recip in rec.items():
            mm = re.search(rf'^{campo}: (.*)$', head, re.M)
            if mm and f'[[{arquivo}]]' in mm.group(1):
                extra[recip].add(f[:-3])
    return extra


def fm_list(xs):
    return '[' + ', '.join(f'"[[{x}]]"' for x in sorted(xs)) + ']'


def yq(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def converter(item, forcar=False):
    arquivo = item['arquivo']
    destino = os.path.join(RAIZ, 'normas', f'{arquivo}.md')
    if os.path.exists(destino) and not forcar:
        print(f'{arquivo}: já existe (use --forcar)')
        return None
    pref = re.match(r'^(.*)-\d+-\d{4}$', arquivo).group(1)
    pag = baixar(item['link'])
    c = campos(pag)
    rev = []          # pontos para a revisão humana
    notas = []
    d = dividir(c['linhas'])
    notas += d['notas']
    if re.match(r'^0\s+[A-ZÀ-Ú]{3}', d['preambulo']):
        d['preambulo'] = 'O' + d['preambulo'][1:]
        notas.append('O preâmbulo começa com o algarismo "0" no lugar da letra "O" no SIA: corrigido para "O".')
    lixo = [l for l in d['assin'] if re.fullmatch(r'[.\s]*|ANEXOS?:?', l.strip())]
    if lixo:
        d['assin'] = [l for l in d['assin'] if l not in lixo]
        notas.append('Linhas do SIA sem texto normativo entre as assinaturas e o anexo foram omitidas: ' + ', '.join(f'"{l.strip()}"' for l in lixo) + '.')
    corpo = preparar_corpo(d['corpo'], notas)

    cfg = {'arquivo': arquivo, 'niveis': {'TITULO': 2, 'CAPITULO': 3, 'SECAO': 4, 'SUBSECAO': 5}}
    citadas = set()
    cfg['pre'] = lambda t: ligar(t, arquivo, pref, citadas)
    pr = Parser(cfg)
    for l in corpo:
        pr.feed(l)
    n_principal = len(pr.items)
    anexo_rot = ''
    if d['anexo_corpo']:
        mrot = re.match(r'^(REGULAMENTO|REGIMENTO|ESTATUTO|ANEXO)', d['anexo_titulo'], re.I)
        anexo_rot = (mrot.group(1).capitalize() if mrot and mrot.group(1).upper() != 'ANEXO' else 'Anexo')
        pr.prefix = 'anexo1_'
        pr.label_prefix = anexo_rot + ', '
        pr.art = None
        pr.head_open = None
        cfg['niveis'] = {'TITULO': 3, 'CAPITULO': 4, 'SECAO': 5, 'SUBSECAO': 5}
        for l in preparar_corpo(d['anexo_corpo'], notas):
            pr.feed(l)
        rev.append(f'anexo com artigos ({anexo_rot}) convertido com IDs anexo1_artN: conferir título e fim do anexo')
    for it in pr.items:
        if it[0] == 'art':
            a = it[1]
            a.heading = a.kids[0].label.rsplit(', caput', 1)[0]
    if not any(it[0] == 'art' for it in pr.items[:n_principal]) and corpo:
        pr.items[:n_principal] = [('raw', f'**Disposição {i} (sem numeração no original)** {{#disposicao{i}}} {l}')
                                  for i, l in enumerate(corpo, 1)]
        n_principal = len(corpo)
        notas.append('O ato não tem artigos: cada parágrafo virou uma "Disposição N (sem numeração no original)", com ID `disposicaoN`.')
    rd = Render(cfg, pr)
    todos = pr.items
    pr.items = todos[:n_principal]
    body = rd.body({})
    body_anexo = []
    if d['anexo_corpo']:
        pr.items = todos[n_principal:]
        body_anexo = [('## ' + ('' if re.match(r'(?i)anexo', d['anexo_titulo']) else 'ANEXO – ') + d['anexo_titulo'] + ' {#anexo1}') if d['anexo_titulo'] else '## ANEXO {#anexo1}', ''] + rd.body({})
    pr.items = todos
    narts = sum(1 for it in pr.items if it[0] == 'art')

    num = str(int(re.sub(r'\D', '', c['numero']) or re.search(r'-(\d+)-\d{4}$', arquivo).group(1)))
    data = iso(c['data']) or item.get('data', '')
    ano = arquivo.rsplit('-', 1)[1]
    if not data:
        dt = re.search(r'(\d{1,2})\s+de\s+(' + RE_MES + r')\s+de\s+' + ano + r'\b', d['titulo'].lower())
        if dt:
            mes = MESES.index(dt[2].replace('marco', 'março')) + 1
            data = f'{ano}-{mes:02}-{int(dt[1]):02}'
            notas.append('Data de assinatura extraída do título do ato no SIA.')
    pub = iso(c['data_pub'])
    rot = ROTULO.get(pref, pref)
    num_titulo = formatar_numero(num)
    titulo = f'{rot} nº {num_titulo}, de {data_extenso(data)}' if data else f'{rot} nº {num_titulo}/{ano}'
    # ementa: a do texto (linha após o título) ou a do campo Ementa do SIA
    pub_txt = ''
    mpub = re.match(r'^\(?\s*(D\.?\s?O\.?\s?E|DOE|Data\s+DIOE|Publicad|Publicação|Diário Oficial)[^)]*\)?\.?\s*', d['ementa_txt'], re.I)
    if mpub:
        pub_txt = mpub.group(0).strip()
        d['ementa_txt'] = d['ementa_txt'][mpub.end():].strip()
        notas.append(f'Indicação de publicação no SIA, antes do preâmbulo: "{pub_txt}".')
    if d['ementa_txt']:
        ementa = d['ementa_txt']
        ementa_nota = ''
    else:
        ementa = c['ementa_sia']
        ementa_nota = ' (sem ementa no texto; ementa do cadastro do SIA)'
        rev.append('ementa tirada do cadastro do SIA (o texto não traz ementa): conferir se resume o ato')
    if not ementa:
        rev.append('ementa ausente no texto e no cadastro do SIA')
    elif re.match(r'^PORTARIA\s+(?:GABINETE$|(?:IAP|IAT)\s+N[º°])', ementa, re.I):
        rev.append('ementa contém apenas identificação do ato ou gabinete: conferir')
    elif re.search(r'(?:\.{3}|…)\s*$', ementa) or (not d['ementa_txt'] and len(ementa) >= 180 and ementa[-1].isalpha()):
        rev.append('ementa possivelmente truncada: conferir o final na publicação')

    texto_total = ' '.join(c['linhas'])
    situacao = 'vigente'
    obs = c['obs']
    if re.search(r'revoi?gad', obs, re.I):
        rev.append(f'Observação do SIA fala em revogação: "{obs[:200]}" — conferir situação e revogado_por')
    if re.search(r'alterad|nova reda', obs, re.I):
        rev.append(f'Observação do SIA fala em alteração: "{obs[:200]}" — conferir alterado_por e texto compilado')

    # preâmbulo e considerandos
    L = lambda t: rd.links(t, 'corpo')
    linhas_pre = []
    if d['preambulo']:
        linhas_pre.append(f'**Preâmbulo** {{#preambulo}} {L(d["preambulo"])}')
        linhas_pre.append('')
    for i, cc in enumerate(d['cons'], 1):
        linhas_pre.append(f'- **Considerando {i}** {{#preambulo_cons{i}}} {L(cc)}')
    if d['cons']:
        linhas_pre.append('')
    if d['resolve']:
        linhas_pre += [d['resolve'], '']

    # relações
    revoga = set()
    altera = set()
    trecho_revoga = (r'\b(?:revoga(?:-se|m-se|das?|dos?|ra|r|ndo)?|torn(?:a|ar|ando)\s+sem\s+efeito)\b'
                     r'(?:[^.;]|\.(?=\s*\d)|(?<=\bn)\.(?=[º°])){0,400}')
    data_lista = re.sub(r'\(\?P<[^>]+>', '(?:', DATA)
    item_lista = r'(?:n\.?[º°o]s?\.?\s*)?\d+' + data_lista
    data_complementar = r'(?:\s*,?\s*datad[ao]\s+de\s+\d{1,2}/\d{1,2}/\d{4})?'
    corpo_relacoes = corpo
    for i, linha in enumerate(corpo):
        if i > 1 and re.fullmatch(r'ANEXO (?:[ÚU]NICO|[IVXLCDM]+|\d+)', linha, re.I) and any(
                re.search(r'Diretor[- ]Presidente do Instituto', l, re.I) for l in corpo[max(0, i - 5):i]):
            corpo_relacoes = corpo[:i]
            break
    revogacoes = list(re.finditer(trecho_revoga, '\n'.join(corpo_relacoes), re.I))
    for m in revogacoes:
        for mm in RE_CIT.finditer(m.group(0)):
            sl = alvo_citacao(mm, pref)
            if sl and sl != arquivo:
                trecho = m[0][:mm.start()]
                dispositivo = re.match(
                    r'^revoga\S*\s+(?:[oa]s?\s+)?(?:art(?:igo)?\.?\s+\d|inciso\s|alínea\s|parágrafo\s|n[oa]\s+anexo\b|§)',
                    trecho, re.I)
                dispositivo_antes_da_norma = re.search(
                    r'\b(?:art(?:igo)?\.?\s+\d+[º°o]?|§\s*\d+[º°o]?)\s+d[ao]\s*$', trecho, re.I)
                restricao = re.match(
                    r'\s*,?\s*(?:(?:exclusivamente|apenas|somente)\s+no que se refere\b'
                    r'|(?:os|as)\s+(?:artigos|incisos|alíneas|parágrafos|itens|dispositivos)\s+(?:abaixo|a seguir)\b)',
                    m[0][mm.end():], re.I)
                if dispositivo or dispositivo_antes_da_norma or restricao:
                    altera.add(sl)
                else:
                    revoga.add(sl)
    # Listas de portarias com ou sem abreviação de número em cada referência.
    lista_portarias = re.compile(r'\bPortarias\s+(?:(IAP|IAT)\s+)?(' + item_lista + data_complementar +
                                 r'(?:(?:[,;]\s*(?:e\s+)?|\s+e\s+)' + item_lista + data_complementar + r')*)', re.I)
    trechos = [(m[0], revoga) for m in revogacoes]
    trechos.extend((m[0], revoga) for l in corpo_relacoes
                   if (m := re.search(r'\brevogar\s+as\s+portarias\b.{1,500}', l, re.I)))
    trechos.extend((m[0], altera) for l in corpo_relacoes
                   if (m := re.search(r'\balterar\s+as\s+portarias\b.{1,280}', l, re.I)))
    for trecho, relacao in trechos:
        lista = lista_portarias.search(trecho)
        if not lista:
            continue
        for ref in re.findall(r'(?:^|(?<=[;,])|(?<= e ))\s*(' + item_lista + r')', lista[2], re.I):
            cit = RE_CIT.fullmatch(f'Portaria {lista[1] or ""} {ref}')
            sl = alvo_citacao(cit, pref) if cit else None
            if sl and sl != arquivo:
                relacao.add(sl)
    for l in corpo_relacoes:
        m = re.search(r'\b(?:alterar|incluir|inserir|acrescentar)\s+(?:(?:o|a)\s+)?'
                      r'(?:art(?:igo)?\.?|item|inciso|alínea|parágrafo)\s+.+?\s+da\s+', l, re.I)
        if m and (cit := RE_CIT.match(l, m.end())):
            sl = alvo_citacao(cit, pref)
            if sl and sl != arquivo:
                altera.add(sl)
    def _alts(n):
        if getattr(n, 'alts', None):
            alvo = re.findall(r'\[\[([a-z0-9-]+)[|#]', rd.links(n.text, 'corpo'))
            if alvo:
                altera.add(alvo[0])
        for k in n.kids:
            _alts(k)
    for it in pr.items:
        if it[0] == 'art':
            for k in it[1].kids:
                _alts(k)
    if not altera and re.search(r'passa(m)? a (viger|vigorar|ter) com a (seguinte )?reda|passa(m)? a ter a seguinte reda', texto_total, re.I):
        rev.append('o texto dá nova redação a outra norma, mas o alvo não foi identificado: preencher "altera"')
    if altera:
        rev.append('altera ' + ', '.join(sorted(altera)) + ': se a norma alterada estiver na base, compilar a nova redação nela e preencher alterado_por')
    if revoga:
        rev.append('revoga ' + ', '.join(sorted(revoga)) + ' (detectado pelo texto "revoga..."): conferir e, se a norma revogada estiver na base, atualizá-la (situacao/revogado_por)')
    if re.search(r'revoga\w*(?:-se)?,? [aà]s (?:demais )?disposi|demais disposi[cç][õo]es em contr', texto_total, re.I):
        rev.append('cláusula de revogação genérica ("revogadas as disposições em contrário"): sinalizar revogação tácita, se houver')
    rec = relacoes_reciprocas(arquivo)
    revogadores_base = set(rec.get('revogado_por', ()))
    # observação do SIA: "Revogada pela Portaria ...", "Alterada pela ..."
    for m in re.finditer(r'(revoi?gad|alterad|retificad|re-?ratificad|nova reda|composi[cç][ãa]o alterad)\w*[^.;]{0,160}', obs, re.I):
        campo = 'revogado_por' if re.fullmatch(r'revoi?gad', m.group(1), re.I) else 'alterado_por'
        if campo == 'revogado_por' and re.search(r'\b(art|§|inciso|par[áa]grafo|parcial)', m.group(0), re.I):
            campo = 'alterado_por'
        for mm in RE_CIT.finditer(m.group(0)):
            sl = alvo_citacao(mm, pref)
            if sl and sl != arquivo:
                rec[campo].add(sl)
    if rec.get('revogado_por'):
        situacao = 'revogada'
        if revogadores_base:
            rev.append('a base já registra revogação por ' + ', '.join(sorted(revogadores_base)))
        revogadores_ficha = rec['revogado_por'] - revogadores_base
        if revogadores_ficha:
            rev.append('a ficha do SIA indica revogação por ' + ', '.join(sorted(revogadores_ficha)))
    elif re.search(r'\s[-–—]\s*REVOGAD[AO]\s*\.?$', d['titulo'], re.I):
        situacao = 'revogada'
        rev.append('título da ficha marcado como revogado, sem identificação do revogador')

    cabecalho = ['---', f'norma: {rot} nº {num_titulo}/{ano}', f'arquivo: {arquivo}', f'tipo: {TIPO.get(pref, "portaria")}',
                 *(['esfera: federal'] if pref in FEDERAL else ['esfera: estadual', 'uf: PR']), f'numero: {num}', f'ano: {ano}']
    if data:
        cabecalho.append(f'data_assinatura: {data}')
    if pub:
        cabecalho.append(f'data_publicacao: {pub}')
    if pub_txt:
        cabecalho.append(f'publicacao: {yq(pub_txt.strip("() "))}')
    cabecalho.append(f'orgao: {ORGAO.get(pref, "")}')
    cabecalho.append(f'ementa: {yq(ementa)}')
    corpo_md = '\n'.join(linhas_pre + body)
    tags = sugerir_tags(ementa, ' '.join(corpo) + ' ' + ' '.join(d['cons']))
    rev.append('tags sugeridas automaticamente pelo vocabulário de tags.md: ' + ', '.join(tags) + ' — revisar')

    # fecho, assinaturas, relação e notas
    fim = ['---', '']
    if d['fecho']:
        fim += [f'**Fecho** {{#fecho}} {d["fecho"]}', '']
    if d['assin']:
        fim += [f'**Assinaturas** {{#assinaturas}} ' + ' – '.join(d['assin']), '']
    if body_anexo:
        fim += ['---', ''] + body_anexo
    fim += ['---', '', '## Relação com outras normas {#relacao-outras-normas}', '',
            'Observação do conversor (não é texto normativo):', '']
    if obs:
        fim.append(f'- Observação do cadastro do SIA: "{obs}"')
    if revoga:
        fim.append('- Revoga, segundo o próprio texto: ' + ', '.join(f'[[{x}]]' for x in sorted(revoga)) + '.')
    if not obs and not revoga:
        fim.append('- Sem observações no cadastro do SIA.')
    complemento = item.get('link_pdf', '').strip()
    if complemento == item['link']:
        complemento = ''
    rotulo = ('publicação no Diário Oficial do Estado' if re.match(r'https?://(?:www\.)?dioe\.pr\.gov\.br/', complemento, re.I)
              else 'link complementar da fila')
    fim += ['', '## Notas de transcrição {#notas-transcricao}', '',
            f'Fonte: SIA – Sistema de Informações Ambientais do Paraná (Celepar), consulta de atos normativos ({item["link"]}). '
            'O texto do SIA é digitado no sistema e não é a publicação oficial'
            + (f'; {rotulo}: {complemento}' if complemento else '') + '.', '',
            f'- Convertido automaticamente pelo `scripts/conversor_sia/sia.py`{ementa_nota}.']
    if d['titulo']:
        fim.append(f'- Título no SIA: "{d["titulo"]}".')
    if not pub:
        fim.append('- Data de publicação não informada no SIA (ou "01/01/1900").')
    fim += [f'- {n}' for n in notas]
    sem_marc = [x for x in pr.log if x.startswith('sem marcador')]
    outros = [x for x in pr.log if not x.startswith('sem marcador')]
    if sem_marc:
        fim.append(f'- {len(sem_marc)} parágrafo(s) sem marcador de dispositivo foram unidos ao dispositivo anterior (listas, quadros, títulos internos).')
    if outros:
        fim.append('- Conferência automática do parser: ' + '; '.join(outros) + '.')

    if re.search(r'\banexos?\s+(?:[ivxlcdm]+|\d+|[úu]nico|que integra)\b(?!\s+d[ao]\s+(?:Resolução|Lei|Decreto|Portaria)\b)', ' '.join(corpo), re.I) and not d['anexo_corpo']:
        rev.append('o texto cita anexo, mas o SIA não traz anexo: buscar no DIOE e marcar #anexo-pendente se for o caso')
        fim.insert(fim.index('## Notas de transcrição {#notas-transcricao}') + 4, '- O texto cita anexo(s) que não constam do SIA (não transcritos).')
    corpo_total = corpo_md + '\n'.join(fim)
    cita = set(re.findall(r'\[\[([a-z0-9-]+)[#|\]]', corpo_total)) - {arquivo}
    fm2 = [f'situacao: {situacao}', 'regulamenta: []', f'altera: {fm_list(altera)}', f'alterado_por: {fm_list(rec.get("alterado_por", []))}',
           f'revoga: {fm_list(revoga)}', f'revogado_por: {fm_list(rec.get("revogado_por", []))}', f'cita: {fm_list(cita)}',
           'tags: [' + ', '.join(tags) + ']',
           'fonte: ' + yq(f'SIA/Celepar (consulta de atos normativos, {item["link"].split("?")[-1]}); texto digitado no sistema, não é a publicação oficial'),
           '---', '']
    md = '\n'.join(cabecalho + fm2 + [f'# {titulo} {{#{arquivo}}}', '', f'> **Ementa{ementa_nota and " (cadastro do SIA)"}:** {L(ementa)}', '', '']) \
        + corpo_md + '\n' + '\n'.join(fim) + '\n'
    md = re.sub(r'\n{3,}', '\n\n', md)
    Path(destino).write_text(md, encoding='utf-8')

    # relatório
    if narts == 0:
        rev.append('nenhum artigo reconhecido: o texto ficou como parágrafos soltos — conferir a estrutura')
    if sem_marc:
        rev.append(f'{len(sem_marc)} parágrafo(s) sem marcador unidos ao dispositivo anterior: ' + ' | '.join(x[:90] for x in sem_marc[:6]))
    if outros:
        rev.append('parser: ' + '; '.join(outros))
    if any('ID duplicado' in x for x in outros):
        rev.append('numeração reiniciada (IDs "-dup2"): ver se há sublistas sem marcador no original e registrar nas notas')
    # conferência palavra a palavra: o que está no SIA e não ficou no Markdown (fora rótulos, IDs e links)
    txt_md = md.split('\n---\n', 1)[1].split('## Relação com outras normas')[0]
    txt_md = re.sub(r'\*\*[^*\n]+\*\*|\{#[^}]+\}|\[\[[^|\]]*\||\]\]|^#+ ', ' ', txt_md, flags=re.M)
    txt_md += ' ' + d['titulo'] + ' ' + pub_txt
    txt_md += ' ' + ' '.join(n for n in notas if n.startswith(('Anotação do SIA', 'Linha do SIA', 'Linhas do SIA')))
    texto_conferencia = ' '.join(RE_ORDINAL_PAR.sub('', l) for l in c['linhas'])
    cf = collections.Counter(w.lower() for w in re.findall(r'\w+', texto_conferencia))
    cm = collections.Counter(w.lower() for w in re.findall(r'\w+', txt_md))
    marcador = re.compile(r'^(art|artigo|par[áa]grafo|[úu]nico|primeiro|segundo|terceiro|quarto|quinto|sexto|[ivxlc]+|[a-z]|\d+[º°o]?)$')
    falta = collections.Counter({w: n for w, n in (cf - cm).items() if not marcador.match(w)})
    sobra = cm - cf
    rev.insert(0, f'artigos: {narts}; considerandos: {len(d["cons"])}; palavras no SIA: {sum(cf.values())}; '
                  f'ausentes no md: {sum(falta.values())}; acrescidas: {sum(sobra.values())}')
    if falta:
        rev.append('palavras do SIA ausentes no Markdown: ' + ', '.join(f'{w}×{n}' for w, n in falta.most_common(15)))
    os.makedirs(CACHE, exist_ok=True)
    Path(CACHE, f'{arquivo}.log.txt').write_text('\n'.join(rev) + '\n', encoding='utf-8')
    return rev


def ler_fila():
    with open(FILA, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter=';'))


def marcar(arqs, situacao, lote, responsavel='claude'):
    rows = ler_fila()
    campos_ = list(rows[0].keys())
    for r in rows:
        if r['arquivo'] in arqs:
            r['situacao'] = situacao
            r['lote'] = lote or r['lote']
            r['responsavel'] = responsavel
    with open(FILA, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=campos_, delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    args = sys.argv[1:]
    forcar = '--forcar' in args
    so_baixar = '--so-baixar' in args
    args = [a for a in args if a not in ('--forcar', '--so-baixar')]
    rows = ler_fila()
    if args and args[0] == '--lote':
        n = int(args[1])
        prio = args[args.index('--prioridade') + 1] if '--prioridade' in args else None
        alvo = [r for r in rows if r['situacao'] == 'pendente' and r['fonte'] == 'sia' and r['arquivo']
                and r['esfera'] == 'estadual' and (prio is None or r['prioridade'] == prio)][:n]
    else:
        alvo = [r for r in rows if r['arquivo'] in args]
    falhas = 0
    for r in alvo:
        try:
            if so_baixar:
                baixar(r['link'])
                print(f'{r["arquivo"]}: em cache')
                continue
            rv = converter(r, forcar)
            if rv:
                print(f'== {r["arquivo"]}\n  ' + '\n  '.join(rv))
        except Exception as e:  # segue o lote; o erro vai para a revisão
            falhas += 1
            print(f'== {r["arquivo"]}: ERRO {type(e).__name__}: {e}')
    if falhas:
        sys.exit(f'{falhas} falha(s) em {len(alvo)} ato(s) do SIA')
