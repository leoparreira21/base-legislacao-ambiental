from make import *

def notas(rd, pr, drop):
    log = [l for l in pr.log if not l.startswith(('anotação ',))]
    out = [
        'Fonte: impressão em PDF do texto compilado do Planalto (24 páginas), feita no Safari do iOS, enviada por Leo em 20/12/2026. Cabeçalho institucional, as anotações laterais "Texto compilado" e "(Vide ADPF 623)", o rodapé de cada página (endereço do portal, data e hora, "Página X de Y") e o rodapé "Este texto não substitui o publicado no DOU de 7.6.1990" não transcritos. O arquivo anterior vinha do [ctresb-leis](https://github.com/leoparreira21/ctresb-leis) (commit `15eb09b618f`, texto original do normas.leg.br, sem as alterações); nesta atualização foi refeito a partir do Planalto, mantendo os IDs.',
        '',
        '- Texto compilado: o PDF traz, tachadas, as redações anteriores e os dispositivos revogados (%d trechos). Identificados pelos traços horizontais (PyMuPDF) e omitidos, conforme a regra de 06/10/2026 (só o texto em vigor). Dispositivos revogados ficam só com rótulo, `#revogado` e a anotação.' % len(drop),
        '- Arts. 16, 17, 19 e 21: os parágrafos 1º a 5º vêm impressos sem o sinal "§" ("1º Nas atividades..."); o sinal foi restabelecido no rótulo e no ID (`art16_par1` etc.), como no texto original do DOU.',
        '- Título IV: impresso "TÍTULOS IV" no original; mantido no cabeçalho, lido como Título IV para o reconhecimento da estrutura.',
        '- Art. 5º, incisos XI e XII (incluídos pelo Decreto nº 11.018/2022 e revogados pelo Decreto nº 11.417/2023): o Planalto os imprime sem tachado, com as duas anotações; o texto foi retirado (regra de 06/10/2026), ficando rótulo, `#revogado` e as anotações.',
        '- Art. 13: a remissão "(art. 30, inciso V, segunda parte)" é erro do original (o dispositivo citado é o art. 3º, inciso V, segunda parte); mantida como publicada e ligada ao art. 3º, V.',
        '- O texto do Planalto grafa "Conama", "Ibama" e "Semam/PR" na maior parte dos dispositivos originais; o texto anterior (normas.leg.br) trazia "CONAMA" em alguns deles. Vale a grafia do Planalto.',
        '- Art. 6º-B, § 1º (incluído pelo Decreto nº 6.792/2009): impresso tachado, sem a anotação de revogação que acompanha os demais dispositivos do artigo (revogado por inteiro pelo Decreto nº 9.806/2019); omitido, sem rótulo próprio.',
        '- Arts. 6º-A, 6º-B e 6º-C: na extração, os rótulos "Art. 6o-A", "§ 1o" etc. saíram sem o traço do tachado; o bloco foi tratado como todo tachado, mantidas só as anotações "(Revogado ...)", que o Planalto imprime sem tachado.',
        '- Art. 6º, § 1º: o parêntese final da anotação "(Revogado pelo Decreto nº 9.806, de 2019)" não saiu na extração; restabelecido.',
        '- Art. 7º: a redação original (caput, incisos I a XIV e §§ 1º a 3º) foi revogada por inteiro pelo Decreto nº 1.205/1994, e o artigo voltou com a redação do [[decreto-federal-3942-2001|Decreto nº 3.942/2001]]. Ficou só a redação atual, com os IDs `art7_*`; a revogação de 1994 está registrada aqui e não no histórico.',
        '- Redações intermediárias tachadas (Decretos nº 99.355/1990, 1.205/1994, 1.523/1995, 1.542/1995, 2.120/1997, 9.806/2019, 10.483/2020 e 11.018/2022, entre outros) não entram no histórico de alterações, que lista só a anotação vigente de cada dispositivo.',
        '- Ordinais com "o" sobrescrito transcritos como "º"; grafias anteriores ao Acordo Ortográfico ("conseqüências") mantidas.',
    ]
    if log:
        out.append('- Conferência automática da numeração: ' + '; '.join(log) + '.')
    return out

def fix(t):
    t = re.sub(r'^(\d+º) ', r'§ \1 ', t)
    t = t.replace('TÍTULOS IV', 'TÍTULO IV')
    return t

REV = re.compile(r'\((?:Revogado|Revogada) pelo Decreto nº [\d.]+, de \d{4}\)')

def riscar_tudo(st):
    """Tacha todas as palavras, menos as anotações de revogação (que o Planalto deixa sem tachado)."""
    st = re.sub(r'(~?de) (\d{4}\))\((Revogado)', r'\1 \2 (\3', st)
    st = st.replace('~de 2009)', '~de ~2009)').replace('~de 2019)', '~de ~2019)')
    partes = REV.split(st)
    anns = REV.findall(st)
    out = []
    for k, pt in enumerate(partes):
        out += ['~' + w.lstrip('~') for w in pt.split()]
        if k < len(anns):
            out += anns[k].split()
    return ' '.join(out)

def patch(P):
    P = [dict(r) for r in P]
    def acha(ini):
        return next(i for i, r in enumerate(P) if r['t'].startswith(ini))
    # art. 6, § 1º: o parêntese final da anotação de revogação não saiu na extração
    i = acha('§ 1º As reuniões extraordinárias poderão ser realizadas fora do Distrito Federal, sempre')
    P[i]['st'] += ')'; P[i]['t'] += ')'
    # arts. 6º-A, 6º-B e 6º-C (incluídos em 2009/2019 e revogados): "Art.", "6o-A." e "§ 1o" etc. sem tachado na extração
    i = acha('Art. 6o-A.')
    P[i]['st'] = riscar_tudo(P[i]['st'] + ' ' + P[i + 1]['st'])
    P[i]['t'] = ' '.join(w.lstrip('~') for w in P[i]['st'].split())
    P[i]['s'] = 0.9
    del P[i + 1]
    # art. 7º: redação original revogada por inteiro pelo Decreto nº 1.205/1994 e substituída pela do Decreto nº 3.942/2001
    i = acha('Art. 7º Compete ao CONAMA: (Revogado pelo Decreto nº 1.205, de 1994)')
    assert P[i + 1]['t'].startswith('(Revogado pelo Decreto nº 1.205, de 1994) X')
    del P[i:i + 2]
    return P

cfg = {
    'patch': patch,
    'fix': fix,
    'json': 'd99274', 'arquivo': 'decreto-federal-99274-1990',
    'titulo': 'Decreto Federal nº 99.274, de 6 de junho de 1990',
    'preambulo_re': r'^O PRESIDENTE', 'preambulo_n': 2,
    'niveis': {'TITULO': 3, 'CAPITULO': 4, 'SECAO': 5},
    'revogado_remove_texto': True,
    'ementa_md': 'Regulamenta a Lei nº 6.902, de 27 de abril de 1981, e a Lei nº 6.938, de 31 de agosto de 1981, que dispõem, respectivamente sobre a criação de Estações Ecológicas e Áreas de Proteção Ambiental e sobre a Política Nacional do Meio Ambiente, e dá outras providências.',
    'fm': {
        'norma': '"Decreto Federal nº 99.274/1990"', 'arquivo': 'decreto-federal-99274-1990', 'tipo': 'decreto', 'esfera': 'federal',
        'numero': '99274', 'ano': '1990', 'data_assinatura': '1990-06-06', 'data_publicacao': '1990-06-07',
        'publicacao': 'Diário Oficial da União de 07/06/1990', 'vigencia': 'na data da publicação (art. 45)',
        'orgao': 'Presidência da República',
        'ementa': '"Regulamenta a Lei nº 6.902, de 27 de abril de 1981, e a Lei nº 6.938, de 31 de agosto de 1981, que dispõem, respectivamente sobre a criação de Estações Ecológicas e Áreas de Proteção Ambiental e sobre a Política Nacional do Meio Ambiente, e dá outras providências."',
        'situacao': 'vigente', 'texto': 'compilado',
        'regulamenta': '["[[lei-federal-6902-1981]]", "[[lei-federal-6938-1981]]"]', 'regulamentado_por': '[]', 'altera': '[]',
        'revoga': fm_list(['decreto-federal-88351-1983', 'decreto-federal-89532-1984', 'decreto-federal-91305-1985', 'decreto-federal-93630-1986', 'decreto-federal-94085-1987', 'decreto-federal-94764-1987', 'decreto-federal-94998-1987', 'decreto-federal-96150-1988', 'decreto-federal-97558-1989', 'decreto-federal-97802-1989', 'decreto-federal-98109-1989']),
        'revogado_por': '[]',
        'fonte': '"Planalto (Presidência da República – Casa Civil), impressão do navegador em PDF (Safari/iOS), 24 páginas; \\"Este texto não substitui o publicado no DOU de 7.6.1990\\", enviado por Leo em 20/12/2026; texto anterior importado do ctresb-leis (normas.leg.br, versão original)"',
    },
    'tags': {},
    'assinaturas': lambda a: ['FERNANDO COLLOR', 'Bernardo Cabral'],
    'relacao': [
        '- Regulamento geral da Lei nº 6.938/1981 (Política Nacional do Meio Ambiente) e da Lei nº 6.902/1981 (Estações Ecológicas e Áreas de Proteção Ambiental). O Capítulo IV do Título I (arts. 17 a 22) fixa o licenciamento em três licenças (LP, LI e LO, art. 19) e remete ao Conama os critérios do estudo de impacto ambiental e do Rima (art. 17); a Resolução CONAMA nº 237/1997 e a [[lei-complementar-federal-140-2011|Lei Complementar nº 140/2011]] detalham depois a competência e o procedimento (resumo do conversor, não é texto normativo).',
        '- Os dispositivos sobre a composição e o funcionamento do Conama (arts. 4º a 6º-C e 8º) foram reescritos várias vezes; a composição vigente é a do art. 5º-A, incluído pelo [[decreto-federal-11417-2023|Decreto nº 11.417/2023]], que revogou o art. 5º inteiro. O [[decreto-federal-9806-2019|Decreto nº 9.806/2019]] extinguiu a Câmara Especial Recursal (arts. 6º-A e 6º-B, art. 7º, III) e revogou o recurso ao Conama do art. 43.',
        '- Título III (arts. 33 a 44): as multas em BTN e o rito de recurso ficaram superados, na prática, pela [[lei-federal-9605-1998|Lei nº 9.605/1998]] e pelo [[decreto-federal-6514-2008|Decreto nº 6.514/2008]]; o Planalto não anota revogação expressa desses artigos (exceto o art. 43). Observação do conversor: tratar como revogação tácita, a confirmar.',
        '- Art. 27 (raio de dez quilômetros no entorno das unidades de conservação): a matéria foi depois tratada pela Lei nº 9.985/2000 (zona de amortecimento) e pela Resolução CONAMA nº 428/2010.',
        '- Art. 46: revoga os Decretos nº 88.351/1983 (regulamento anterior da Lei nº 6.938/1981), 89.532/1984, 91.305/1985, 93.630/1986, 94.085/1987, 94.764/1987, 94.998/1987, 96.150/1988, 97.558/1989, 97.802/1989 e 98.109/1989; nenhum deles está na base.',
    ],
    'notas': notas,
}
TAGS = ['sisnama', 'pnma', 'licenciamento-ambiental', 'estudo-impacto-ambiental', 'licenca-previa', 'licenca-instalacao',
        'licenca-operacao', 'unidade-conservacao', 'estacao-ecologica', 'area-de-protecao-ambiental', 'zona-amortecimento',
        'infracao-ambiental', 'multa', 'ctf', 'fiscalizacao', 'termo-compromisso']

EXTRA_FM = '''origem: "ctresb-leis 15eb09b618f federal/decretos/1990/dec-99274-1990-06-06.md (substituído pelo texto compilado do Planalto em 20/12/2026)"
urn: "urn:lex:br:federal:decreto:1990-06-06;99274"'''

DEC46 = [('88.351, de 1º de junho de 1983', 'decreto-federal-88351-1983'), ('89.532, de 6 de abril de 1984', 'decreto-federal-89532-1984'),
         ('91.305, de 3 de junho de 1985', 'decreto-federal-91305-1985'), ('93.630, de 28 de novembro de 1986', 'decreto-federal-93630-1986'),
         ('94.085, de 10 de março de 1987', 'decreto-federal-94085-1987'), ('94.764 de 11 de agosto de 1987', 'decreto-federal-94764-1987'),
         ('94.998, de 5 de outubro de 1987', 'decreto-federal-94998-1987'), ('96.150 de 13 de junho de 1988', 'decreto-federal-96150-1988'),
         ('97.558, de 7 de março de 1989', 'decreto-federal-97558-1989'), ('97.802, de 5 de junho de 1989', 'decreto-federal-97802-1989'),
         ('98.109, de 31 de agosto de 1989', 'decreto-federal-98109-1989')]

def pos(out):
    md = open(out, encoding='utf-8').read()
    md = re.sub(r'^tags: .*$', 'tags: [' + ', '.join(TAGS) + ']', md, count=1, flags=re.M)
    md = re.sub(r'^(fonte: .*)$', lambda m: m.group(1) + '\n' + EXTRA_FM, md, count=1, flags=re.M)
    md = md.replace('### TÍTULO IV –', '### TÍTULOS IV –', 1)
    md = md.replace('(art. [[#art30|30]], inciso V, segunda parte)', '([[#art3_cpt_inc5|art. 30, inciso V, segunda parte]])')
    for txt, sl in DEC46:
        md = md.replace(txt, f'[[{sl}|{txt}]]', 1)
    cita = re.search(r'^cita: \[(.*)\]$', md, re.M)
    atuais = set(re.findall(r'\[\[([a-z0-9-]+)\]\]', cita.group(1)))
    novos = atuais | {sl for _, sl in DEC46} | {'decreto-federal-6514-2008', 'lei-federal-9605-1998', 'lei-complementar-federal-140-2011'}
    md = md.replace(cita.group(0), 'cita: ' + fm_list(sorted(novos)))
    open(out, 'w', encoding='utf-8').write(md)

if __name__ == '__main__':
    build(cfg)
    pos(f"{REPO}/normas/{cfg['arquivo']}.md")
