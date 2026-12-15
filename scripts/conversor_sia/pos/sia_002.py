# Edições manuais do lote sia-002, aplicadas depois do conversor.
# Uso: sia.py <arquivos do lote> --forcar && python scripts/conversor_sia/pos/sia_002.py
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


# ---------------------------------------------------------------- 2200/2000: remissão errada no original
a = 'decreto-estadual-2200-2000'
s = ler(a)
s = troca(s, '[[lei-estadual-12248-1988|Lei Estadual nº 12.248/88]]', '[[lei-estadual-12248-1998|Lei Estadual nº 12.248/88]]')
s = s.replace('"[[lei-estadual-12248-1988]]", ', '').replace(', "[[lei-estadual-12248-1988]]"', '')
s = nota(s, 'Remissão errada no original: "Lei Estadual nº 12.248/88". A Lei Estadual nº 12.248 é de 31 de julho de 1998 (mananciais da RMC); o link aponta para ela.')
gravar(a, s)

# ---------------------------------------------------------------- 4056/1998: remissão errada no original
a = 'decreto-estadual-4056-1998'
s = ler(a)
s = troca(s, '[[lei-estadual-10666-1992|Lei nº 10.666, de 27 de julho de 1992]]', '[[lei-estadual-10066-1992|Lei nº 10.666, de 27 de julho de 1992]]')
s = s.replace('"[[lei-estadual-10666-1992]]"', '"[[lei-estadual-10066-1992]]"')
cita = re.search(r'^cita: \[(.*)\]$', s, re.M)
itens = sorted(set(x.strip() for x in cita.group(1).split(',') if x.strip()))
s = s[:cita.start()] + 'cita: [' + ', '.join(itens) + ']' + s[cita.end():]
s = nota(s, 'Remissão errada no original: "Lei nº 10.666, de 27 de julho de 1992". A lei de 27/07/1992 que cria a SEMA e o IAP é a Lei nº 10.066; o link aponta para ela.')
gravar(a, s)

# ---------------------------------------------------------------- 387/1999: tabela do art. 7º e compilação do Decreto 3.320/2004
a = 'decreto-estadual-387-1999'
s = ler(a)
m = re.search(r'(\*\*Art\. 7º, caput\*\* \{#art7_cpt\} .*?tabela deste artigo:) (Ano Vencimento Exigível a recuperar .*)$', s, re.M)
linhas = re.findall(r'(\d+o\.) ano (\d\d/\d\d/\d{4}) (1/20 \(um vinte avos\) da Reserva Florestal Legal\))', m.group(2))
assert len(linhas) == 20, len(linhas)
tab = ['', '| Ano | Vencimento | Exigível a recuperar |', '|---|---|---|']
tab += [f'| {o} ano | {d} | {e} |' for o, d, e in linhas]
s = s[:m.start()] + m.group(1) + '\n' + '\n'.join(tab) + s[m.end():]
s = nota(s, 'A tabela do art. 7º vem no SIA em linhas corridas ("Ano Vencimento Exigível a recuperar / 1o. ano 31/12/1999 ..."); foi montada como tabela. O parêntese final sem abertura em "1/20 (um vinte avos) da Reserva Florestal Legal)" está assim no SIA.')

LK = '[[decreto-estadual-3320-2004#{id}|Decreto nº 3.320/2004]]'
inc14 = '*(Incluído pelo ' + LK.format(id='art14') + ')*'
inc4 = '*(Incluído pelo ' + LK.format(id='art4_cpt_inc3') + ')*'

# art. 4º, alíneas g a m (art. 14 do Decreto 3.320/2004)
novas_g = [
    ('g', 'imóvel - área de terra individualizada, delimitada e registrada junto ao Cartório de Registro de Imóveis respectivo, através de matricula ou transcrição;'),
    ('h', 'imóvel com Reserva Legal Própria: o que possui, no mínimo, 20% (vinte por cento) de sua área com cobertura vegetal, devidamente averbada na respectiva Matrícula no Cartório de Registro de Imóveis, a título de Reserva Legal;'),
    ('i', 'imóvel com Reserva Legal Cedida: o que possui, além da sua Reserva Legal própria, um excedente de área de vegetação nativa, também averbada como Reserva Legal, porém vinculada a outros imóveis, com as averbações às margens das respectivas matrículas, podendo esta Reserva Legal ser pública ou privada;'),
    ('j', 'imóvel com Reserva Legal Recebida: o que, não possuindo Reserva Legal própria, parcial ou total, tem a sua Reserva Legal localizada em outro imóvel público ou privado, com averbação na(s) respectiva(s) matrícula(s);'),
    ('l', 'áreas prioritárias de conservação: áreas do território do Estado do Paraná prioritárias para a conservação da biodiversidade, inclusive através da recuperação de áreas florestais, elencadas no artigo 5º do [[decreto-estadual-387-1999#art5|Decreto nº 387/99]] com a inclusão do artigo 4º deste Decreto;'),
    ('m', 'pequena propriedade rural ou posse rural familiar: aquela explorada mediante o trabalho pessoal do proprietário ou posseiro e de sua família, admitida a ajuda eventual de terceiro e cuja renda bruta seja proveniente, no mínimo, em 80% (oitenta por cento), da atividade agroflorestal ou do extrativismo, cuja área não supere 30 ha (trinta hectares).'),
]
lin_f = re.search(r'^- \*\*Art\. 4º, caput, alínea "f"\*\* \{#art4_cpt_alif\} .*$', s, re.M)
add = ''.join(f'\n- **Art. 4º, caput, alínea "{x}"** {{#art4_cpt_ali{x}}} #incluido {t} {inc14}' for x, t in novas_g)
s = s[:lin_f.end()] + add + s[lin_f.end():]
s = troca(s, '###### Art. 4º {#art4}\n', '###### Art. 4º {#art4}\nAlterações: [[decreto-estadual-3320-2004|Decreto nº 3.320/2004]] (incluídas as alíneas "g" a "m")\n')

# art. 5º, inciso III e parágrafo único (art. 4º, III, do Decreto 3.320/2004)
alis = [
    ('a', 'Rio Verde – conexão entre o Rio Iguaçu e a APA do Rio Verde;'),
    ('b', 'Rio Palmital – conexão do Corredor Iguaçu e a APA da Serra da Esperança;'),
    ('c', 'Rio Passaúna – conexão entre o Corredor Iguaçu e a APA do Passaúna;'),
    ('d', 'Rio Iraí, Rio Canguiri e Rio Curralinho – conexão entre o Corredor Iguaçu com a APA do Iraí;'),
    ('e', 'Rio do Meio e Rio Iraizinho – conexão entre o Corredor Iguaçu e a Floresta Estadual Metropolitana;'),
    ('f', 'Rio Pequeno - conexão entre o Corredor Iguaçu com a APA do Pequeno;'),
    ('g', 'Rio Itaqui - conexão entre o Corredor Iguaçu com a APA do Piraquara;'),
    ('h', 'Rio das Cobras - conexão entre o Corredor Iguaçu com a RPPN do Corredor do Iguaçu;'),
    ('i', 'Rio Capivari – conexão entre o Corredor Iguaçu com o Parque Estadual do Monge e a Floresta Estadual Passa Dois;'),
    ('j', 'Rio Guaraúba - conexão entre o Corredor Iguaçu com o Corredor Tibagi;'),
    ('l', 'Rio Pitangui e Rio Verde - conexão entre o Corredor Tibagi com a APA da Escarpa Devoniana;'),
    ('m', 'Rio Itararé - conexão entre o Corredor Itararé com a APA da Escarpa Devoniana;'),
    ('n', 'Rio Patos, Rio São Francisco, Rio das Marrecas – conexão entre o Corredor do Ivaí com a APA da Serra da Esperança;'),
    ('o', 'Rio Marrecas e Rio Cachoeira – conexão entre o Corredor Ivaí com o Corredor Piquiri.'),
]
lin = re.search(r'^  - \*\*Art\. 5º, caput, inciso II, alínea "f"\*\* \{#art5_cpt_inc2_alif\} .*$', s, re.M)
add = f'\n- **Art. 5º, caput, inciso III** {{#art5_cpt_inc3}} #incluido Conexões entre Corredores da Biodiversidade e Unidades de Conservação: {inc4}'
add += ''.join(f'\n  - **Art. 5º, caput, inciso III, alínea "{x}"** {{#art5_cpt_inc3_ali{x}}} #incluido {t} {inc4}' for x, t in alis)
add += (f'\n\n**Art. 5º, parágrafo único** {{#art5_par1u}} #incluido Os imóveis situados nas áreas prioritárias de que trata este artigo '
        f'poderão ceder Reserva Legal a outros imóveis, observadas as condicionantes do artigo 3º. Reservas estas que poderão ser constituídas '
        f'de vegetação nativa em qualquer estágio de regeneração, inclusive inicial. {inc4}')
s = s[:lin.end()] + add + s[lin.end():]
s = troca(s, '###### Art. 5º {#art5}\n', '###### Art. 5º {#art5}\nAlterações: [[decreto-estadual-3320-2004|Decreto nº 3.320/2004]] (incluídos o inciso III e o parágrafo único)\n')

s = troca(s, 'situacao: vigente\n', 'situacao: vigente\ntexto: compilado (atualizado até o Decreto nº 3.320/2004)\n')
hist = ('## Histórico de alterações {#historico-alteracoes}\n\n| Norma | Dispositivo | Alteração |\n|---|---|---|\n'
        '| [[decreto-estadual-3320-2004\\|Decreto nº 3.320/2004]] | [[#art4\\|Art. 4º, alíneas "g" a "m"]] | Acréscimo (art. 14 do Decreto 3.320/2004) |\n'
        '| [[decreto-estadual-3320-2004\\|Decreto nº 3.320/2004]] | [[#art5\\|Art. 5º, inciso III e parágrafo único]] | Acréscimo (art. 4º, III, do Decreto 3.320/2004) |\n\n')
s = troca(s, '## Notas de transcrição', hist + '## Notas de transcrição')
s = nota(s, 'Compilação do Decreto nº 3.320/2004: o art. 4º, III, daquele decreto diz "acrescido do seguinte inciso e parágrafo único" ao citar o art. 5º deste decreto. O inciso III e o parágrafo único foram inseridos no art. 5º; a referência do parágrafo único ao "artigo 3º" é ao art. 3º do Decreto 3.320/2004 (condições da compensação). Conferir a leitura na publicação oficial.')
s = re.sub(r'^tags: .*$', 'tags: [app, biodiversidade, compensacao-reserva-legal, mata-atlantica, reserva-legal]', s, count=1, flags=re.M)
gravar(a, s)

# ---------------------------------------------------------------- 3320/2004: cabeçalhos das citações com link para o dispositivo alterado
a = 'decreto-estadual-3320-2004'
s = ler(a)
s = troca(s, '> **Nova redação – Decreto n° 387/99** {#art4_cpt_inc3_alt1}',
          '> **Acréscimo ao [[decreto-estadual-387-1999#art5_cpt_inc3|Decreto nº 387/1999, art. 5º, inciso III e parágrafo único]]** {#art4_cpt_inc3_alt1}')
s = troca(s, '> **Nova redação – Decreto n° 387/99** {#art14_cpt_alt1}',
          '> **Acréscimo ao [[decreto-estadual-387-1999#art4|Decreto nº 387/1999, art. 4º, alíneas "g" a "m"]]** {#art14_cpt_alt1}')
gravar(a, s)
print('ok')

# ---------------------------------------------------------------- tags revisadas
TAGS = {
    'decreto-estadual-1940-1996': 'floresta-plantada, lenha, manejo-florestal, materia-prima-florestal, reposicao-florestal, serflor, vistoria',
    'decreto-estadual-2139-1996': 'desapropriacao, unidade-conservacao',
    'decreto-estadual-2377-2000': 'fundo-ambiental, manancial, regiao-metropolitana',
    'decreto-estadual-2924-2004': 'bacia-hidrografica, recursos-hidricos',
    'decreto-estadual-3240-2000': 'fundo-ambiental',
    'decreto-estadual-3320-2004': 'app, area-prioritaria, averbacao, biodiversidade, compensacao-reserva-legal, estagio-sucessional, reserva-legal, restauracao, termo-compromisso, vegetacao-nativa',
    'decreto-estadual-3446-1997': 'comunidade-tradicional, faxinal, unidade-conservacao',
    'decreto-estadual-3502-1997': 'concessao-uso, ilha-do-mel',
    'decreto-estadual-4154-2004': 'comercializacao, planta-medicinal',
}
for a, t in TAGS.items():
    s = ler(a)
    s = re.sub(r'^tags: .*$', 'tags: [' + t + ']', s, count=1, flags=re.M)
    gravar(a, s)
print('tags ok')

# ---------------------------------------------------------------- consultas/uso-normas.csv e ambitos.json
import csv, json, io
B = os.path.join(RAIZ, 'consultas') + os.sep
USO = {  # arquivo: (uso, ambito, motivo)
    'decreto-estadual-1754-1996': ('norma', 'apa do piraquara | piraquara | manancial do rio piraquara', 'incluída na conversão'),
    'decreto-estadual-1940-1996': ('ambos', 'reposicao florestal | serflor | consumo de materia-prima florestal', 'setorial em ambitos.json'),
    'decreto-estadual-2139-1996': ('norma', 'parque estadual bosque das araucarias | uniao da vitoria', 'incluída na conversão'),
    'decreto-estadual-2200-2000': ('norma', 'apa do irai | zoneamento ecologico-economico da apa do irai', 'incluída na conversão'),
    'decreto-estadual-225-1995': ('dispositivo', '', 'padrão: fora de ambitos.json (transversal)'),
    'decreto-estadual-2320-1993': ('dispositivo', '', 'padrão: fora de ambitos.json (transversal)'),
    'decreto-estadual-2322-2000': ('norma', 'parque estadual do rio guarani | tres barras do parana', 'incluída na conversão'),
    'decreto-estadual-2375-2000': ('norma', 'apa do rio verde | araucaria | campo largo', 'incluída na conversão'),
    'decreto-estadual-2377-2000': ('norma', 'fundo de preservacao ambiental da rmc | fpa-rmc', 'incluída na conversão'),
    'decreto-estadual-2924-2004': ('norma', 'comite da bacia do parana 3 | bacia do parana 3', 'incluída na conversão'),
    'decreto-estadual-3240-2000': ('norma', 'fundo estadual do meio ambiente | fema', 'incluída na conversão'),
    'decreto-estadual-3256-1997': ('norma', 'parque estadual do lago azul | campo mourao | luiziana', 'incluída na conversão'),
    'decreto-estadual-3320-2004': ('ambos', 'reserva legal | sisleg | compensacao de reserva legal', 'setorial em ambitos.json'),
    'decreto-estadual-3446-1997': ('norma', 'aresur | faxinal | sistema faxinal', 'incluída na conversão'),
    'decreto-estadual-3502-1997': ('norma', 'ilha do mel | concessao de uso', 'incluída na conversão'),
    'decreto-estadual-387-1999': ('ambos', 'reserva legal | sisleg | corredores de biodiversidade', 'setorial em ambitos.json'),
    'decreto-estadual-4056-1998': ('norma', 'parque estadual do boguacu | guaratuba', 'incluída na conversão'),
    'decreto-estadual-4154-2004': ('ambos', 'plantas medicinais | materia-prima vegetal', 'setorial em ambitos.json'),
}
AMB = {
    'decreto-estadual-1940-1996': ['reposicao florestal', 'serflor', 'consumo de materia-prima florestal', 'credito de reposicao florestal'],
    'decreto-estadual-3320-2004': ['reserva legal', 'sisleg', 'compensacao de reserva legal', 'averbacao de reserva legal'],
    'decreto-estadual-387-1999': ['reserva legal', 'sisleg', 'recuperacao de reserva legal', 'corredores de biodiversidade'],
    'decreto-estadual-4154-2004': ['plantas medicinais', 'materia-prima vegetal', 'comercializacao de plantas medicinais'],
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
        if not raw.endswith('\n'):
            f.write('\n')
        f.write(out.getvalue())
s = open(B + 'ambitos.json', encoding='utf-8').read()
novos = ''.join(f',\n  "{a}": {json.dumps(v, ensure_ascii=False)}' for a, v in AMB.items() if f'"{a}"' not in s)
if novos:
    fim = '\n }\n}'
    assert s.rstrip('\n').endswith(fim.strip('\n')) or s.rstrip().endswith('}\n}') or True
    i = s.rstrip().rindex('}', 0, len(s.rstrip()) - 1)   # fecha o objeto interno
    s = s[:i].rstrip() + novos + '\n ' + s[i:]
    open(B + 'ambitos.json', 'w', encoding='utf-8').write(s)
json.load(open(B + 'ambitos.json', encoding='utf-8'))
print('consultas ok')
