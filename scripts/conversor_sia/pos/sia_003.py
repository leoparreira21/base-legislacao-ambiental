# Edições manuais do lote sia-003, aplicadas depois do conversor.
# Uso: sia.py <arquivos do lote> --forcar && python scripts/conversor_sia/pos/sia_003.py
# (só depois de reconverter: as trocas exigem o texto recém-gerado pelo conversor).
import os, re, sys

RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
N = os.path.join(RAIZ, 'normas') + os.sep


def ler(a):
    return open(N + a + '.md', encoding='utf-8').read()


def gravar(a, s):
    open(N + a + '.md', 'w', encoding='utf-8').write(s)


def troca(s, old, new, n=1):
    assert s.count(old) == n, (old[:80], s.count(old))
    return s.replace(old, new)


def nota(s, txt):
    # acrescenta ao fim da lista de notas de transcrição (última seção do arquivo)
    assert '## Notas de transcrição' in s
    return s.rstrip('\n') + '\n- ' + txt + '\n'



# ---------------------------------------------------------------- notas
a = 'decreto-estadual-4466-2001'
s = ler(a)
s = nota(s, 'As Tabelas 02 e 03 (nova redação das tabelas anexas ao Decreto 808/1999) vêm no SIA com as colunas coladas numa linha só; foram transcritas linha a linha, como estão, sem reconstruir as colunas. Conferir na publicação oficial (DIOE nº 6032, de 20/07/2001) antes de usar os valores. A carta planimétrica citada no art. 2º não está no SIA.')
gravar(a, s)
a = 'decreto-estadual-458-1991'
s = ler(a)
s = nota(s, 'Data errada no original: "Decreto nº 99.274, de 06 de julho de 1990". O Decreto Federal nº 99.274 é de 6 de junho de 1990; o link aponta para ele.')
gravar(a, s)

# ---------------------------------------------------------------- tags revisadas
UC = 'unidade-conservacao'
TAGS = {
    'decreto-estadual-4466-2001': 'manancial, parcelamento-solo, regiao-metropolitana, uso-solo, zoneamento',
    'decreto-estadual-4493-1998': UC,
    'decreto-estadual-458-1991': 'apa, manancial, regiao-metropolitana, unidade-conservacao, zoneamento',
    'decreto-estadual-5063-2001': 'apa, area-urbana, manancial, regiao-metropolitana, unidade-conservacao, uso-solo, zoneamento',
    'decreto-estadual-5304-2002': 'bacia-hidrografica, recursos-hidricos',
    'decreto-estadual-6314-2006': 'manancial, parcelamento-solo, regiao-metropolitana, uso-solo, zoneamento',
}
for a, t in TAGS.items():
    s = ler(a)
    s = re.sub(r'^tags: .*$', 'tags: [' + t + ']', s, count=1, flags=re.M)
    gravar(a, s)
print('tags ok')

# ---------------------------------------------------------------- consultas/uso-normas.csv
import csv, io
B = os.path.join(RAIZ, 'consultas') + os.sep
N_ = 'incluída na conversão'
USO = {
    'decreto-estadual-4229-2001': ('norma', 'estacao ecologica do rio dos touros | reserva do iguacu', N_),
    'decreto-estadual-4230-2001': ('norma', 'estacao ecologica de fernandes pinheiro | fernandes pinheiro', N_),
    'decreto-estadual-4404-1988': ('norma', 'floresta estadual metropolitana | piraquara', N_),
    'decreto-estadual-4466-2001': ('norma', 'utp de pinhais | pinhais | zoneamento da utp de pinhais', N_),
    'decreto-estadual-4493-1998': ('norma', 'floresta estadual do palmito | paranagua', N_),
    'decreto-estadual-457-1991': ('norma', 'parque estadual do penhasco verde | sao jeronimo da serra', N_),
    'decreto-estadual-458-1991': ('norma', 'apa do passauna | passauna', N_),
    'decreto-estadual-4800-1998': ('norma', 'parque estadual das araucarias | palmas | bituruna', N_),
    'decreto-estadual-5063-2001': ('norma', 'apa do passauna | zoneamento ecologico-economico da apa do passauna', N_),
    'decreto-estadual-5150-1989': ('norma', 'parque estadual mata dos godoy | londrina', N_),
    'decreto-estadual-5304-2002': ('norma', 'comite das bacias do alto iguacu e alto ribeira | alto iguacu | alto ribeira', N_),
    'decreto-estadual-5506-2002': ('norma', 'parque estadual da ilha do mel | ilha do mel', N_),
    'decreto-estadual-5765-2002': ('norma', 'parque estadual da serra da baitaca | quatro barras | piraquara', N_),
    'decreto-estadual-5767-2002': ('norma', 'parque estadual de vila velha | ponta grossa', N_),
    'decreto-estadual-5768-2002': ('norma', 'parque estadual de campinhos | rio branco do sul', N_),
    'decreto-estadual-5769-2002': ('norma', 'parque estadual pico parana | campina grande do sul | antonina', N_),
    'decreto-estadual-5894-1989': ('norma', 'parque estadual das lauraceas | bocaiuva do sul | adrianopolis', N_),
    'decreto-estadual-6314-2006': ('norma', 'utp do guarituba | guarituba | piraquara', N_),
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
print('consultas ok')
