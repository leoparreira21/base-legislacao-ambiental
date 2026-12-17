#!/usr/bin/env python3
"""Monta (ou atualiza) a fila de normas a incluir na base: fila/fila.csv.

Uso:
  python scripts/triar_fila.py <planilha.xlsx>     # lê as abas Normas, Conferência DER e Planilha1
  python scripts/triar_fila.py --status            # resumo da fila (sem planilha)

A planilha de origem é a "Normas SIA - conferência DER" enviada por Leo:
  - Normas: atos do PR listados no SIA (celepar7.pr.gov.br/sia) e acréscimos do DER;
  - Conferência DER: atos da coletânea do DER/PR, com situação jurídica pesquisada;
  - Planilha1: lista federal do MMA (ano, documento, número, ato, ementa, área, assunto, link, status, revoga).

Cada linha da fila tem:
  id            chave estável (arquivo previsto, ou origem:linha quando o nome não se deduz)
  arquivo       nome previsto do arquivo em normas/ (padrão do README); vazio se não deduzível
  norma, esfera, data, ementa
  fonte         sia | legislacao-pr | dioe | iap-pdf | planalto | dou | conama | outro
  link, link_pdf
  categoria     normativa | efeito-concreto | administrativa | revogada | exaurida | indefinida
                (efeito-concreto: RPPN de um imóvel, retificação, prorrogação, revogação simples... fica na fila com prioridade 4;
                 administrativa, exaurida e revogada entram como descartadas até decisão de Leo)
  prioridade    1 (alta) a 5 (baixa); vazia nas descartadas
  situacao      pendente | na-base | descartada | em-andamento | convertida | revisada
  responsavel   quem pegou a norma (claude, codex, leo...)
  lote          identificador do lote de conversão
  der           situação jurídica segundo a Conferência DER (quando houver)
  obs           observações (revogador, ressalvas)

Ao rodar de novo, as colunas situacao (exceto na-base, recalculada), responsavel, lote e obs já preenchidas
são preservadas. Os arquivos já presentes em normas/ viram situacao na-base.
"""
import csv, os, re, sys, collections, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILA = os.path.join(RAIZ, 'fila', 'fila.csv')
CAMPOS = ['id', 'arquivo', 'norma', 'esfera', 'data', 'ementa', 'fonte', 'link', 'link_pdf', 'categoria', 'prioridade',
          'situacao', 'responsavel', 'lote', 'der', 'obs']
PRESERVAR = ['responsavel', 'lote', 'obs']

# tipo na planilha -> (prefixo do arquivo, rótulo, esfera)
TIPOS = {
    'portaria iap': ('portaria-iap', 'Portaria IAP', 'estadual'),
    'resolucao sema': ('resolucao-sema', 'Resolução SEMA', 'estadual'),
    'resolucao conama': ('resolucao-conama', 'Resolução CONAMA', 'federal'),
    'portaria suderhsa': ('portaria-suderhsa', 'Portaria SUDERHSA', 'estadual'),
    'portaria surehma': ('portaria-surehma', 'Portaria SUREHMA', 'estadual'),
    'decreto estadual': ('decreto-estadual', 'Decreto Estadual', 'estadual'),
    'decreto pr': ('decreto-estadual', 'Decreto Estadual', 'estadual'),
    'lei estadual': ('lei-estadual', 'Lei Estadual', 'estadual'),
    'lei pr': ('lei-estadual', 'Lei Estadual', 'estadual'),
    'lei complementar pr': ('lei-complementar-estadual', 'Lei Complementar Estadual', 'estadual'),
    'decreto federal': ('decreto-federal', 'Decreto Federal', 'federal'),
    'lei federal': ('lei-federal', 'Lei Federal', 'federal'),
    'lei complementar federal': ('lei-complementar-federal', 'Lei Complementar Federal', 'federal'),
    'decreto-lei': ('decreto-lei-federal', 'Decreto-Lei', 'federal'),
    'portaria ibama': ('portaria-ibama', 'Portaria IBAMA', 'federal'),
    'portaria mma': ('portaria-mma', 'Portaria MMA', 'federal'),
    'portaria jbrj': ('portaria-jbrj', 'Portaria JBRJ', 'federal'),
    'instrucao normativa ibama': ('instrucao-normativa-ibama', 'Instrução Normativa IBAMA', 'federal'),
    'in ibama': ('instrucao-normativa-ibama', 'Instrução Normativa IBAMA', 'federal'),
    'instrucao normativa icmbio': ('instrucao-normativa-icmbio', 'Instrução Normativa ICMBio', 'federal'),
    'in icmbio': ('instrucao-normativa-icmbio', 'Instrução Normativa ICMBio', 'federal'),
    'instrucao normativa mma': ('instrucao-normativa-mma', 'Instrução Normativa MMA', 'federal'),
    'resolucao sedest': ('resolucao-sedest', 'Resolução SEDEST', 'estadual'),
    'resolucao cema': ('resolucao-cema', 'Resolução CEMA', 'estadual'),
    'resolucao cerh': ('resolucao-cerh', 'Resolução CERH', 'estadual'),
    'resolucao contran': ('resolucao-contran', 'Resolução CONTRAN', 'federal'),
    'portaria iat': ('portaria-iat', 'Portaria IAT', 'estadual'),
}

# Ementas de atos de pessoal e de gestão interna (não normativos para a base)
ADMIN = re.compile(
    r'licen[cç]a especial|funcion[aá]ri|servidor(es)?\b.*(designa|lota|f[eé]rias)|f[eé]rias|di[aá]rias|'
    r'^\W*(o|a) (diretor|secret[aá]ri|engenheir|bi[oó]log|ge[oó]log|advogad|chefe)|para responder por|'
    r'respond(er|a) pel[ao] (expediente|secretaria|diretoria|chefia)|substitui[cç][aã]o d[oa] (titular|chefe)|'
    r'comiss[aã]o (especial )?de licita[cç][aã]o|comiss[aã]o (para|de) (instaura|sindic|processo administrativo)|'
    r'sindic[aâ]ncia|processo administrativo disciplinar|apura[cç][aã]o (das|de) irregularidade|'
    r'(designa|nomeia|exonera|dispensa)r?\b.*\b(servidor|funcion|t[eé]cnico|membro|presidente|coordenador)|'
    r'^\W*(designar|nomear|exonerar|lotar|tornar sem efeito a (designa|nomea))|^\W*dispensar (o|a|do cargo|da fun)|'
    r'delega(r)? (compet|poder|atribui)|gratifica[cç][aã]o|ajuda de custo|tempo integral|regime de trabalho|'
    r'cess[aã]o de (servidor|funcion)|aposentadoria|vac[aâ]ncia|(criar|constituir|instituir) (a )?comiss[aã]o|'
    r'composi[cç][aã]o d[aoe]s? (comiss|c[aâ]mara|grupo|conselho)|supervisores de|controle interno|progress[aã]o|'
    r'quadro pr[oó]prio|planejamento anual|plano de cargos|estagi[aá]ri|residentes? t[eé]cnic',
    re.I)
# Atos de efeito concreto: valem para um caso (um imóvel, uma licença, um prazo) ou só mexem em outro ato.
CONCRETO = re.compile(
    r'(reconhec|ratific|declara)\w* .{0,40}(rppn|reserva particular)|plano de manejo d[ao]s? (rppn|reserva particular)|^\W*(re-?)?ratifica|^\W*retifica|prorroga|(conceder|concede) mais|'
    r'suspend(e|er) os efeitos|^\W*revoga(r)? (a|o) (portaria|resolu|decreto)|licen[cç]a ambiental simplificada|'
    r'\bLAS n|designa(r)? chefia|percentuais (definitivos|provis)|icms ecol[oó]gico|acidente de vazamento|'
    r'aprova(r)? o plano de a[cç][aã]o',
    re.I)
EXAURIDO = re.compile(r'(prorroga|suspende|altera) (o )?prazo|calend[aá]rio de|feriado|ponto facultativo|'
                      r'expediente (do|no) dia|hor[aá]rio de (expediente|funcionamento)', re.I)


def sem_acento(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower().strip()


def so_num(x):
    s = str(x or '').strip()
    s = re.sub(r'(?<=\d)\.(?=\d{3})', '', s)
    m = re.search(r'\d+', s)
    return str(int(m.group())) if m else ''


def fonte_de(link):
    l = (link or '').lower()
    for chave, nome in (('celepar7.pr.gov.br/sia', 'sia'), ('legislacao.pr.gov.br', 'legislacao-pr'),
                        ('dioe.pr.gov.br', 'dioe'), ('iap.pr.gov.br', 'iap-pdf'), ('iat.pr.gov.br', 'iap-pdf'),
                        ('planalto.gov.br', 'planalto'), ('in.gov.br', 'dou'), ('conama', 'conama')):
        if chave in l:
            return nome
    return 'outro' if l.startswith('http') else ''


def link_de(c):
    if c.hyperlink is not None and c.hyperlink.target:
        return c.hyperlink.target
    v = c.value
    return v if isinstance(v, str) and v.startswith('http') else ''


def data_br(s):
    m = re.match(r'(\d{2})/(\d{2})/(\d{4})', str(s or ''))
    if m and m.group(3) != '1900':
        return f'{m.group(3)}-{m.group(2)}-{m.group(1)}'
    if hasattr(s, 'year'):
        return f'{s.year:04d}-{s.month:02d}-{s.day:02d}'
    return ''


def tipo_e_nome(rotulo):
    """'Lei Estadual 1.211/1953' ou 'Decreto PR 458/1991' -> (prefixo, rótulo, esfera, numero, ano)"""
    m = re.match(r'(.+?)\s+(?:n[º°o]\s*)?(\d[\d.]*)\s*/\s*(\d{4})', rotulo or '')
    if not m:
        return None
    t = TIPOS.get(sem_acento(m.group(1)))
    if not t:
        return None
    return t + (so_num(m.group(2)), m.group(3))


def classificar(ementa, prefixo):
    e = ementa or ''
    if ADMIN.search(e):
        return 'administrativa'
    if EXAURIDO.search(e):
        return 'exaurida'
    if CONCRETO.search(e):
        return 'efeito-concreto'
    return 'normativa'


PRIORIDADE_PR = {'lei-estadual': 1, 'lei-complementar-estadual': 1, 'decreto-estadual': 1, 'resolucao-sema': 1,
                 'resolucao-sedest': 1, 'resolucao-cema': 1, 'portaria-iap': 2, 'portaria-iat': 2,
                 'portaria-suderhsa': 3, 'portaria-surehma': 3}


def ler_planilha(caminho):
    import openpyxl
    wb = openpyxl.load_workbook(caminho)
    itens = collections.OrderedDict()

    def add(it):
        chave = it['arquivo'] or it['id']
        it['id'] = chave
        if chave in itens:          # mesma norma em duas abas: completa o que faltar
            velho = itens[chave]
            for k, v in it.items():
                if v and not velho.get(k):
                    velho[k] = v
            return velho
        itens[chave] = it
        return it

    # --- aba Normas (PR) ---
    ws = wb['Normas']
    for i, row in enumerate(ws.iter_rows(min_row=2), start=2):
        tipo = (row[0].value or '').strip()
        if not tipo:
            continue
        t = TIPOS.get(sem_acento(tipo))
        num = so_num(row[1].value)
        data = data_br(row[3].value)
        ano = data[:4] if data else (str(row[2].value) if isinstance(row[2].value, int) else '')
        if not t:
            tn = tipo_e_nome(tipo)
            if tn:
                pref, rot, esf, num, ano = tn
            else:
                pref, rot, esf = '', tipo, 'estadual'
        else:
            pref, rot, esf = t
        if pref == 'portaria-iap' and ano and int(ano) >= 2020:
            pref, rot = 'portaria-iat', 'Portaria IAT'   # o IAP virou IAT (Lei 20.070/2019); o SIA manteve o rótulo antigo
        if sem_acento(tipo) in ('portaria conjunta', 'atos conjuntos'):
            pref = ''      # órgãos só se conhecem pelo texto
        arquivo = f'{pref}-{num}-{ano}' if pref and num and ano else ''
        ementa = re.sub(r'\s+', ' ', str(row[5].value or '')).strip()
        link = link_de(row[6])
        pdf = link_de(row[7])
        extra = [link_de(c) for c in row[8:12]]
        revogador = (row[8].value or '') if len(row) > 8 and isinstance(row[8].value, str) and not row[8].value.startswith('Abrir') else ''
        if not link and pdf:
            link, pdf = pdf, ''
        cat = classificar(ementa, pref) if ementa else 'indefinida'
        it = add({'id': f'normas:{i}', 'arquivo': arquivo, 'norma': f'{rot} nº {row[1].value or num}/{ano}' if num else rot,
                  'esfera': esf, 'data': data, 'ementa': ementa[:300], 'fonte': fonte_de(link), 'link': link,
                  'link_pdf': pdf, 'categoria': cat, 'prioridade': '', 'situacao': 'pendente', 'responsavel': '', 'lote': '',
                  'der': '', 'obs': f'revogador indicado: {revogador}' if revogador else ''})
        if esf == 'federal':
            it['prioridade'] = '5'
        elif cat in ('normativa', 'indefinida'):
            it['prioridade'] = str(PRIORIDADE_PR.get(pref, 2))
        elif cat == 'efeito-concreto':
            it['prioridade'] = '4'

    # --- aba Conferência DER ---
    if 'Conferência DER' in wb.sheetnames:
        ws = wb['Conferência DER']
        for i, row in enumerate(ws.iter_rows(min_row=9), start=9):
            rot = row[1].value
            if not rot or not isinstance(rot, str):
                continue
            tn = tipo_e_nome(rot)
            if not tn:
                continue
            pref, rotulo, esf, num, ano = tn
            arquivo = f'{pref}-{num}-{ano}'
            situ = row[7].value or ''
            link = link_de(row[8]) or link_de(row[13])
            revog = row[9].value or ''
            obs = '; '.join(x for x in (f'revogador: {revog}' if revog else '', str(row[12].value or '')[:300]) if x)
            cat = 'revogada' if str(situ).lower().startswith('revogação total') else 'normativa'
            it = add({'id': f'der:{i}', 'arquivo': arquivo, 'norma': f'{rotulo} nº {num}/{ano}', 'esfera': esf.lower() if False else esf,
                      'data': '', 'ementa': '', 'fonte': fonte_de(link), 'link': link, 'link_pdf': '', 'categoria': cat,
                      'prioridade': '', 'situacao': 'pendente', 'responsavel': '', 'lote': '', 'der': situ, 'obs': obs})
            it['der'] = situ
            if situ and str(situ).lower().startswith('revogação total'):
                it['categoria'] = 'revogada'
            if it['categoria'] in ('normativa', 'indefinida'):
                # atos da coletânea do DER sobem para prioridade 1
                it['prioridade'] = '1' if esf == 'estadual' else '4'
            else:
                it['prioridade'] = ''
            if obs and obs not in it['obs']:
                it['obs'] = '; '.join(x for x in (it['obs'], obs) if x)

    # --- aba Planilha1 (federal, MMA) ---
    if 'Planilha1' in wb.sheetnames:
        ws = wb['Planilha1']
        for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if not row[1]:
                continue
            t = TIPOS.get(sem_acento(row[1]))
            num = so_num(row[2])
            ano = str(row[0] or '')
            arquivo = f'{t[0]}-{num}-{ano}' if t and num and ano else ''
            status = (row[8] or '').upper()
            area = row[6] or ''
            if area == 'GESTÃO ADMINISTRATIVA DO ÓRGÃO':
                cat = 'administrativa'
            elif status == 'REVOGADO':
                cat = 'revogada'
            elif status in ('ATO EXAURIDO', 'TORNADO SEM EFEITO', 'SEM EFEITO'):
                cat = 'exaurida'
            else:
                cat = 'normativa'
            link = row[7] or ''
            add({'id': f'federal:{i}', 'arquivo': arquivo, 'norma': str(row[3] or '').strip(), 'esfera': 'federal', 'data': '',
                 'ementa': re.sub(r'\s+', ' ', str(row[4] or ''))[:300], 'fonte': fonte_de(link), 'link': link, 'link_pdf': '',
                 'categoria': cat, 'prioridade': '5' if cat == 'normativa' else '', 'situacao': 'pendente', 'responsavel': '',
                 'lote': '', 'der': '', 'obs': f'MMA: {status.lower()}; área: {area.lower()}'})
    return list(itens.values())


def na_base():
    nomes = set()
    for pasta in (os.path.join(RAIZ, 'normas'), os.path.join(RAIZ, 'normas', 'auxiliares')):
        if os.path.isdir(pasta):
            nomes |= {f[:-3] for f in os.listdir(pasta) if f.endswith('.md')}
    return nomes


def gravar(itens):
    os.makedirs(os.path.dirname(FILA), exist_ok=True)
    antigos = {}
    if os.path.exists(FILA):
        with open(FILA, encoding='utf-8-sig', newline='') as f:
            antigos = {r['id']: r for r in csv.DictReader(f, delimiter=';')}
    base = na_base()
    for it in itens:
        old = antigos.get(it['id'])
        if old:
            for k in PRESERVAR:
                if old.get(k):
                    it[k] = old[k]
            if old.get('situacao') and old['situacao'] not in ('pendente', 'na-base'):
                it['situacao'] = old['situacao']
        if it['arquivo'] in base and it['situacao'] in ('pendente', 'descartada', 'na-base'):
            it['situacao'] = 'na-base'
        elif it['situacao'] == 'na-base':
            it['situacao'] = 'pendente'
        if it['situacao'] == 'pendente' and it['categoria'] in ('administrativa', 'exaurida', 'revogada'):
            it['situacao'] = 'descartada'
    ordem = {'1': 0, '2': 1, '3': 2, '4': 3, '5': 4, '': 9}
    itens.sort(key=lambda x: (ordem.get(x['prioridade'], 9), x['esfera'] != 'estadual', x['arquivo'] or 'zz', x['id']))
    with open(FILA, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS, delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(itens)


def status():
    with open(FILA, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f, delimiter=';'))
    print(f'{len(rows)} itens na fila ({FILA})')
    c = collections.Counter((r['esfera'], r['situacao']) for r in rows)
    for k, v in sorted(c.items()):
        print(f'  {k[0]:9} {k[1]:13} {v}')
    pend = collections.Counter((r['esfera'], r['prioridade'], r['fonte']) for r in rows if r['situacao'] == 'pendente')
    print('pendentes por esfera, prioridade e fonte:')
    for k, v in sorted(pend.items()):
        print(f'  {k[0]:9} p{k[1] or "-"} {k[2] or "(sem link)":14} {v}')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--status':
        status()
    elif len(sys.argv) > 1:
        gravar(ler_planilha(sys.argv[1]))
        status()
    else:
        print(__doc__)
