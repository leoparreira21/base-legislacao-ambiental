# Edições manuais do lote pr-001 (leis estaduais com texto do portal), aplicadas depois do conversor.
# Uso (na raiz, SIA_CACHE apontando para o cache do portal):
#   python scripts/conversor_sia/portal.py <as 16 normas do lote> --forcar
#   python scripts/conversor_sia/pos/sia_006.py
# Também compila a LC 170/2014 na lei-complementar-estadual-59-1991 (lote sia-005): rodar uma vez só sobre ela,
# ou restaurá-la do git antes de repetir. As demais edições são sobre arquivos recém-convertidos.
import csv
import io
import json
import os
import re
import sys

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
N = os.path.join(RAIZ, 'normas') + os.sep
sys.path.insert(0, os.path.join(RAIZ, 'scripts', 'conversor_sia'))
import sia  # noqa: E402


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


def historico(s, linhas):
    if '## Histórico de alterações' not in s:
        s = troca(s, '## Notas de transcrição', '## Histórico de alterações {#historico-alteracoes}\n\n'
                  '| Norma | Dispositivo | Alteração |\n|---|---|---|\n\n## Notas de transcrição')
    i = s.index('## Histórico de alterações')
    j = s.index('\n\n', s.index('|---|---|---|', i))
    return s[:j] + ''.join('\n' + l for l in linhas) + s[j:]


def fm_add(s, campo, slug):
    m = re.search(rf'^{campo}: \[(.*)\]$', s, re.M)
    itens = [x.strip() for x in m.group(1).split(',') if x.strip()]
    novo = f'"[[{slug}]]"'
    if novo not in itens:
        itens.append(novo)
    return s[:m.start()] + f'{campo}: [' + ', '.join(sorted(itens)) + ']' + s[m.end():]


def fm_set(s, campo, valor):
    return re.sub(rf'^{campo}: .*$', f'{campo}: {valor}', s, count=1, flags=re.M)


def recita(s, arquivo):
    corpo = s.split('\n---\n', 1)[1]
    cita = set(re.findall(r'\[\[([a-z0-9-]+)[#|\]]', corpo)) - {arquivo}
    return fm_set(s, 'cita', sia.fm_list(cita))


def plano(txt):
    """Texto do blockquote sem a marcação de links, para o campo `ementa`."""
    return re.sub(r'\[\[[^\]|]+\|([^\]]*)\]\]', r'\1', re.sub(r'\[\[#[^\]|]+\|([^\]]*)\]\]', r'\1', txt))


def sumula(a, texto=None):
    """Põe a súmula no campo/ blockquote `Ementa` e deixa só a fórmula de promulgação no Preâmbulo.
    Sem `texto`: a súmula é o que vem antes de "A Assembl[e]ia" no Preâmbulo (10155, 18295) ou no próprio blockquote."""
    s = ler(a)
    m = re.search(r'^\*\*Preâmbulo\*\* \{#preambulo\} (.*)$', s, re.M)
    q = re.search(r'^> \*\*Ementa[^:]*:\*\*(.*)$', s, re.M)
    corte = re.search(r'\s*(A Assembl[ée]ia Legislativa|Assembleia Legislativa)', (m.group(1) if m and not q.group(1).strip() else q.group(1)))
    if q.group(1).strip():          # súmula e fórmula na mesma linha do blockquote (20223, 20929, 21023)
        suma, formula = q.group(1)[:corte.start()].strip(), q.group(1)[corte.start():].strip()
        s = s[:q.start()] + '> **Ementa:** ' + suma + '\n\n**Preâmbulo** {#preambulo} ' + formula + s[q.end():]
    else:                            # súmula dentro do Preâmbulo (10155, 18295)
        suma, formula = m.group(1)[:corte.start()].strip(), m.group(1)[corte.start():].strip()
        s = s[:m.start()] + '**Preâmbulo** {#preambulo} ' + formula + s[m.end():]
        s = s[:q.start()] + '> **Ementa:** ' + suma + s[q.end():]
    s = fm_set(s, 'ementa', sia.yq(plano(suma)))
    s = nota(s, 'Súmula e fórmula de promulgação vinham na mesma linha no portal: separadas aqui em Ementa e Preâmbulo.')
    gravar(a, s)


# ---------------------------------------------------------------- súmulas
for a in ('lei-estadual-10155-1992', 'lei-estadual-18295-2014', 'lei-estadual-20223-2020',
          'lei-estadual-20929-2021', 'lei-estadual-21023-2022'):
    sumula(a)

a = 'lei-estadual-19219-2017'
s = ler(a)
s = troca(s, '> **Ementa:** Ementa: ', '> **Ementa:** ')
s = fm_set(s, 'ementa', sia.yq(re.search(r'^> \*\*Ementa:\*\* (.*)$', s, re.M).group(1)))
s = nota(s, 'O portal traz a súmula precedida da palavra "Ementa:"; retirada do campo.')
gravar(a, s)

# ---------------------------------------------------------------- 18295/2014: remissão interna errada no preâmbulo
a = 'lei-estadual-18295-2014'
s = ler(a)
s = troca(s, 'nos termos do art. [[#art24|24]] da Constituição Federal', 'nos termos do art. 24 da Constituição Federal')
s = fm_add(s, 'altera', 'lei-estadual-12945-2000')
s = recita(s, a)
s = nota(s, 'Preâmbulo/súmula: "nos termos do art. 24 da Constituição Federal" (a competência concorrente do art. 24 da CF), não o art. 24 desta Lei; o conversor tinha ligado ao art. 24 da própria norma e o link foi desfeito.')
s = nota(s, 'O [[#art68_cpt|art. 68]] revoga o art. 7º e o art. 63 da [[lei-estadual-11054-1995|Lei 11.054/1995]] e o inciso VIII do § 3º do art. 2º da [[lei-estadual-12945-2000|Lei 12.945/2000]]; '
         'a [[lei-estadual-18189-2014|Lei 18.189/2014]], de agosto do mesmo ano, já tinha revogado os dois primeiros. Revogação parcial: as normas alteradas continuam em vigor nas demais partes.')
gravar(a, s)

# ---------------------------------------------------------------- 15001/2006: dispositivos alterados depois revogados
a = 'lei-estadual-15001-2006'
s = ler(a)
s = nota(s, 'O art. 7º da [[lei-estadual-11054-1995|Lei 11.054/1995]], que esta Lei alterou, foi revogado pela [[lei-estadual-18189-2014|Lei 18.189/2014]] (art. 1º, I) e de novo pela '
         '[[lei-estadual-18295-2014|Lei 18.295/2014]] (art. 68, I). Não foi encontrada revogação nominal desta Lei: fica como vigente, mas sem efeito prático sobre o art. 7º revogado.')
gravar(a, s)

# ---------------------------------------------------------------- 18189/2014: revoga dispositivos da Lei Florestal e a Lei 13.448/2002
a = 'lei-estadual-18189-2014'
s = ler(a)
s = fm_add(s, 'altera', 'lei-estadual-11054-1995')
s = fm_add(s, 'revoga', 'lei-estadual-13448-2002')
s = nota(s, 'Revoga o art. 7º e o art. 63 da [[lei-estadual-11054-1995|Lei 11.054/1995]] (revogação parcial: registrada como `altera`) e toda a [[lei-estadual-13448-2002|Lei 13.448/2002]] (auditoria ambiental compulsória), '
         'que ainda não está na base (o portal só mostra a anotação de revogação). Grafia do original mantida no art. 1º, I: "o art. 7º e o art, 63".')
gravar(a, s)

# ---------------------------------------------------------------- LC 170/2014 altera a LC 59/1991 (lote sia-005) e é compilada nela
a = 'lei-complementar-estadual-170-2014'
s = ler(a)
s = fm_add(s, 'altera', 'lei-complementar-estadual-59-1991')
s = nota(s, 'A nova redação do art. 4º, caput, termina em "será feita a seguinte maneira:" no portal; os incisos do art. 4º não são citados e continuam como na [[lei-complementar-estadual-59-1991|LC 59/1991]]. '
         'Uma LC 249/2022 (fora da base) revogou a LC 59/1991.')
gravar(a, s)

a = 'lei-complementar-estadual-59-1991'
s = ler(a)
L170 = '*(Redação dada pela [[lei-complementar-estadual-170-2014#art1_cpt|Lei Complementar 170 de 31/03/2014]])*'
velho_ement = 'Dispõe sobre a repartição de 5% do ICMS, a que alude o art.2º da [[lei-estadual-9491-1990|Lei 9.491/90]], aos municípios com mananciais de abastecimento e unidades de conservação ambiental, assim como adota outras providências.'
novo_ement = 'dispõe sobre a repartição do ICMS, a que alude o art. 2º da [[lei-estadual-9491-1990|Lei nº 9.491, de 21 de dezembro de 1990]], aos municípios com mananciais de abastecimento e unidades de conservação ambiental.'
s = troca(s, '> **Ementa:** ' + velho_ement, '> **Ementa:** ' + novo_ement[0].upper() + novo_ement[1:] + ' ' + L170)
s = fm_set(s, 'ementa', sia.yq('Dispõe sobre a repartição do ICMS, a que alude o art. 2º da Lei nº 9.491, de 21 de dezembro de 1990, aos municípios com mananciais de abastecimento e unidades de conservação ambiental.'))
art3_old = 'Os municípios contemplados na presente lei pelo critério de mananciais, são aqueles que abrigam em seu território parte ou o todo de bacias hidrográficas de mananciais de abastecimento público para municípios vizinhos.'
art3_new = ('#redacao-alterada Os municípios contemplados na presente Lei pelo critério de mananciais são aqueles que abrigam em seu território parte ou o todo de bacias hidrográficas e mananciais de abastecimento público atual para municípios vizinhos, '
            'e aqueles que abrigam em seu território parte ou o todo de áreas de interesse de mananciais de abastecimento público reconhecidas por decreto estadual. ' + L170)
s = troca(s, '{#art3_cpt} ' + art3_old, '{#art3_cpt} ' + art3_new)
art4_old = 'A repartição de cinco por cento(5%) do ICMS a que alude o artigo 2º da [[lei-estadual-9491-1990|Lei Estadual nº 9491, de 21 de dezembro de 1990]], será feita da seguinte maneira:'
art4_new = '#redacao-alterada A repartição de cinco por cento do ICMS ecológico a que alude o art. 2º da [[lei-estadual-9491-1990|Lei nº 9.491, de 21 de dezembro de 1990]], será feita a seguinte maneira:'
s = troca(s, '{#art4_cpt} ' + art4_old, '{#art4_cpt} ' + art4_new)
# a anotação fica no fim do caput, depois da lista que o SIA deixou colada nele
s = re.sub(r'(\{#art4_cpt\} #redacao-alterada .*?para municípios com unidades de conservação ambiental\.)', r'\1 ' + L170, s, count=1)
assert s.count(L170) == 3, s.count(L170)
s = fm_add(s, 'alterado_por', 'lei-complementar-estadual-170-2014')
s = recita(s, a)
s = historico(s, ['| [[lei-complementar-estadual-170-2014|Lei Complementar 170/2014]] | Súmula (ementa) | nova redação |',
                  '| [[lei-complementar-estadual-170-2014|Lei Complementar 170/2014]] | [[#art3_cpt|Art. 3º, caput]] | nova redação |',
                  '| [[lei-complementar-estadual-170-2014|Lei Complementar 170/2014]] | [[#art4_cpt|Art. 4º, caput]] | nova redação |'])
s = nota(s, 'Súmula (ementa), [[#art3_cpt|art. 3º]] e [[#art4_cpt|caput do art. 4º]] com a redação da [[lei-complementar-estadual-170-2014|LC 170/2014]]. '
         'Redações originais (SIA): súmula "Dispõe sobre a repartição de 5% do ICMS, a que alude o art.2º da Lei 9.491/90, aos municípios com mananciais de abastecimento e unidades de conservação ambiental, assim como adota outras providências."; '
         'art. 3º, caput, "Os municípios contemplados na presente lei pelo critério de mananciais, são aqueles que abrigam em seu território parte ou o todo de bacias hidrográficas de mananciais de abastecimento público para municípios vizinhos."; '
         'art. 4º, caput, "A repartição de cinco por cento(5%) do ICMS a que alude o artigo 2º da Lei Estadual nº 9491, de 21 de dezembro de 1990, será feita da seguinte maneira:". '
         'A lista de 50%/50% que o SIA deixou colada ao caput do art. 4º é a original (incisos que a LC 170 não cita).')
gravar(a, s)

# ---------------------------------------------------------------- tags revisadas
TAGS = {
    'lei-complementar-estadual-170-2014': 'icms-ecologico, manancial, unidade-conservacao, abastecimento',
    'lei-estadual-10155-1992': 'reposicao-florestal, materia-prima-florestal, floresta-plantada',
    'lei-estadual-1211-1953': 'patrimonio-cultural, bem-cultural, multa',
    'lei-estadual-12248-1998': 'manancial, abastecimento, bacia-hidrografica, regiao-metropolitana, parcelamento-solo, zoneamento, fiscalizacao, multa',
    'lei-estadual-15001-2006': 'reserva-legal, vegetacao-nativa, condominio',
    'lei-estadual-16939-2011': 'vegetacao-nativa, manejo-florestal, producao-florestal',
    'lei-estadual-17445-2012': 'empreendimento-rodoviario, fiscalizacao, divida-ativa, processo-administrativo',
    'lei-estadual-17722-2013': 'asfalto, reciclagem, pneu',
    'lei-estadual-18189-2014': 'auditoria, reserva-legal',
    'lei-estadual-18295-2014': 'pra, car, reserva-legal, app, termo-compromisso, regularizacao, area-rural-consolidada, imovel-rural, vegetacao-nativa, utilidade-publica, interesse-social, supressao-vegetacao, modulo-fiscal',
    'lei-estadual-19219-2017': 'empreendimento-rodoviario',
    'lei-estadual-20223-2020': 'mata-atlantica, vegetacao-nativa, manejo-florestal, plantio-florestal, producao-florestal',
    'lei-estadual-20929-2021': 'compensacao, impacto-ambiental, licenciamento-ambiental, unidade-conservacao, medida-compensatoria',
    'lei-estadual-21023-2022': 'fundicao, residuo-industrial, gerador, licenciamento-ambiental',
    'lei-estadual-7109-1979': 'poluicao, licenciamento-ambiental, multa, fiscalizacao',
    'lei-estadual-8014-1984': 'conservacao-solo, erosao, uso-solo, area-prioritaria',
}
for a, t in TAGS.items():
    s = ler(a)
    s = re.sub(r'^tags: .*$', 'tags: [' + t + ']', s, count=1, flags=re.M)
    gravar(a, s)
print('tags ok')

# ---------------------------------------------------------------- consultas/uso-normas.csv e ambitos.json
B = os.path.join(RAIZ, 'consultas') + os.sep
N_ = 'incluída na conversão'
T_ = 'padrão: fora de ambitos.json (transversal)'
S_ = 'setorial em ambitos.json'
USO = {
    'lei-complementar-estadual-170-2014': ('ambos', 'icms ecologico | mananciais de abastecimento | unidades de conservacao', S_),
    'lei-estadual-10155-1992': ('dispositivo', '', T_),
    'lei-estadual-1211-1953': ('norma', 'tombamento | patrimonio historico e artistico | patrimonio natural', S_),
    'lei-estadual-12248-1998': ('ambos', 'mananciais da regiao metropolitana de curitiba | protecao de mananciais da rmc', S_),
    'lei-estadual-15001-2006': ('dispositivo', '', T_),
    'lei-estadual-16939-2011': ('dispositivo', '', T_),
    'lei-estadual-17445-2012': ('norma', 'taxa de fiscalizacao | faixa de dominio | rodovia estadual | der', S_),
    'lei-estadual-17722-2013': ('norma', 'asfalto borracha | massa asfaltica | borracha de pneus inserviveis', S_),
    'lei-estadual-18189-2014': ('dispositivo', '', T_),
    'lei-estadual-18295-2014': ('ambos', '', T_),
    'lei-estadual-19219-2017': ('norma', 'rodovia estadual | acostamento | bordo da pista | der', S_),
    'lei-estadual-20223-2020': ('norma', 'araucaria | araucaria angustifolia | pinheiro do parana', S_),
    'lei-estadual-20929-2021': ('dispositivo', '', T_),
    'lei-estadual-21023-2022': ('norma', 'areia descartada de fundicao | adf | fundicao', S_),
    'lei-estadual-7109-1979': ('ambos', '', T_),
    'lei-estadual-8014-1984': ('norma', 'conservacao do solo agricola | erosao rural | uso do solo agricola', S_),
}
AMB = {
    'lei-complementar-estadual-170-2014': ['icms ecologico', 'repasse de icms por mananciais', 'repasse de icms por unidades de conservacao'],
    'lei-estadual-1211-1953': ['tombamento', 'patrimonio historico e artistico'],
    'lei-estadual-12248-1998': ['manancial da rmc', 'area de manancial'],
    'lei-estadual-17445-2012': ['faixa de dominio de rodovia', 'taxa de fiscalizacao de faixa de dominio'],
    'lei-estadual-17722-2013': ['asfalto borracha', 'pavimentacao com borracha de pneu'],
    'lei-estadual-19219-2017': ['rodovia estadual', 'acostamento'],
    'lei-estadual-20223-2020': ['araucaria', 'pinheiro do parana'],
    'lei-estadual-21023-2022': ['areia descartada de fundicao', 'fundicao'],
    'lei-estadual-8014-1984': ['conservacao do solo agricola', 'erosao rural'],
}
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
