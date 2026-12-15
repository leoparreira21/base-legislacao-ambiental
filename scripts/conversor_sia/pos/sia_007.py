# Edições manuais do lote pr-002 (decretos estaduais e a Lei 13.448/2002 com texto do portal).
# Uso (na raiz, SIA_CACHE apontando para o cache do portal):
#   python scripts/conversor_sia/portal.py <as 18 normas do lote> --forcar
#   python scripts/conversor_sia/pos/sia_007.py
# Também compila o Decreto 11.660/2014 no 2.200/2000 e o 11.684/2014 no 1.454/1999 (lotes sia-001 e sia-002):
# rodar uma vez só sobre eles, ou restaurá-los do git antes de repetir.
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


def sem_nota_parser(s):
    return re.sub(r'^- Conferência automática do parser: .*\n', '', s, flags=re.M)


def historico(s, linhas):
    if '## Histórico de alterações' not in s:
        s = troca(s, '## Notas de transcrição', '## Histórico de alterações {#historico-alteracoes}\n\n'
                  '| Norma | Dispositivo | Alteração |\n|---|---|---|\n\n## Notas de transcrição')
    i = s.index('## Histórico de alterações')
    j = s.index('\n\n', s.index('|---|---|---|', i))
    return s[:j] + ''.join('\n' + l for l in linhas) + s[j:]


def fm_add(s, campo, slug):
    m = re.search(rf'^{campo}: \[(.*)\]$', s, re.M)
    if not m:   # campo ausente (ex.: regulamentado_por nas leis): entra depois de `regulamenta`
        r = re.search(r'^regulamenta: \[.*\]$', s, re.M)
        s = s[:r.end()] + f'\n{campo}: []' + s[r.end():]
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


def anot(slug, ancora, rotulo, verbo='Redação dada'):
    return f'*({verbo} pelo [[{slug}#{ancora}|{rotulo}]])*'


def troca_dispositivo(s, id_, novo, anotacao, tag='#redacao-alterada'):
    """Troca o texto do dispositivo `{#id}` (uma linha, com ou sem marcador de lista) pela nova redação."""
    m = re.search(rf'^(.*\{{#{re.escape(id_)}\}}) (.*)$', s, re.M)
    assert m, id_
    velho = m.group(2)
    s = s[:m.start()] + f'{m.group(1)} {tag} {novo} {anotacao}' + s[m.end():]
    return s, velho


def insere_depois(s, id_ref, linha):
    m = re.search(rf'^.*\{{#{re.escape(id_ref)}\}}.*$', s, re.M)
    assert m, id_ref
    return s[:m.end()] + '\n' + linha + s[m.end():]


def quote(a, alt):
    s = ler(a)
    i = s.index('{#' + alt + '}')
    j = s.index('\n\n', i)
    bloco = s[i:j]
    t = ' '.join(l.lstrip('> ').strip() for l in bloco.split('\n')[1:])
    return t.strip('“” ')


# ---------------------------------------------------------------- 13448/2002: revogada, regulamentada pelo Decreto 2.076/2003
a = 'lei-estadual-13448-2002'
s = ler(a)
s = nota(s, 'Revogada pela [[lei-estadual-18189-2014|Lei 18.189/2014]] (art. 1º, II). O portal mostra todo o texto riscado na visualização "Alterado" e a anotação '
         '"(Revogado pela Lei 18189 de 26/08/2014)"; o texto aqui é o da visualização "Original", a publicação de 14/01/2002. Mantida na base como texto histórico porque outras normas '
         'a citam ([[portaria-iap-51-2010]], [[resolucao-cema-24-2002]], [[resolucao-cema-65-2008]], [[resolucao-cema-70-2009]]).')
s = fm_add(s, 'regulamentado_por', 'decreto-estadual-2076-2003')
gravar(a, s)

a = 'decreto-estadual-2076-2003'
s = ler(a)
s = fm_add(s, 'regulamenta', 'lei-estadual-13448-2002')
s = nota(s, 'Regulamenta a [[lei-estadual-13448-2002|Lei 13.448/2002]], revogada expressamente pela [[lei-estadual-18189-2014|Lei 18.189/2014]] (art. 1º, II). '
         '**Possível revogação tácita (caducidade) do regulamento**: o portal não traz anotação de revogação do decreto; mantido como vigente até confirmação.')
gravar(a, s)

# ---------------------------------------------------------------- regulamentos de leis da base
for a, lei in (('decreto-estadual-11515-2018', 'lei-estadual-18295-2014'),):
    s = ler(a)
    s = fm_add(s, 'regulamenta', lei)
    gravar(a, s)
    s = ler(lei)
    s = fm_add(s, 'regulamentado_por', a)
    gravar(lei, s)

a = 'decreto-estadual-1591-2015'
s = ler(a)
s = fm_add(s, 'regulamenta', 'lei-estadual-17134-2012')
s = troca(s, '- **Art. 7º, caput, inciso IX** {#art7_cpt_inc9-dup2} a execução do PIP;',
          '- **Art. 7º, caput, inciso XIX** {#art7_cpt_inc19} a execução do PIP;')
s = sem_nota_parser(s)
s = nota(s, '[[#art7_cpt|Art. 7º, caput]]: o inciso da "execução do PIP" vem numerado "IX" no portal, repetindo o inciso IX; pela sequência (XVIII, XX) é o inciso XIX. '
         'O ID é `art7_cpt_inc19`; o algarismo "IX" do original é erro de numeração.')
gravar(a, s)

# ---------------------------------------------------------------- 4435/2016: títulos numerados lidos como incisos
a = 'decreto-estadual-4435-2016'
s = ler(a)
for k, (id_, num, tit) in enumerate((
        ('art1_par1u_inc1', 'I', 'DA DELIMITAÇÃO DAS ÁREAS DE INTERESSE DE MANANCIAIS DE ABASTECIMENTO PÚBLICO DA REGIÃO METROPOLITANA DE CURITIBA'),
        ('art4_par1u_inc2', 'II', 'DAS DIRETRIZES GERAIS PARA A GESTÃO DA ÁREA DE INTERESSE DE MANANCIAIS DE ABASTECIMENTO PÚBLICO DA RMC'),
        ('art5_par1u_inc3', 'III', 'DOS PROJETOS DE PARCELAMENTO E OCUPAÇÃO DO SOLO NAS ÁREAS DE INTERESSE DE MANANCIAIS DE ABASTECIMENTO PÚBLICO DA RMC'),
        ('art6_cpt_inc4', 'IV', 'DISPOSIÇÕES FINAIS')), 1):
    m = re.search(rf'^- \*\*[^\n]*\{{#{id_}\}} {re.escape(tit)}\n', s, re.M)
    assert m, id_
    s = s[:m.start()] + s[m.end():]
    j = s.index('###### Art.', m.start())
    s = s[:j] + f'### {num} – {tit} {{#sub{k}}}\n\n' + s[j:]
s = sem_nota_parser(s)
s = nota(s, 'Quatro títulos numerados com algarismo romano ("I - DA DELIMITAÇÃO...", "II - DAS DIRETRIZES...", "III - DOS PROJETOS...", "IV - DISPOSIÇÕES FINAIS") vêm no portal depois do art. 1º, '
         'do art. 4º, do art. 5º e do art. 6º, como se fossem incisos desses artigos. Foram transcritos como cabeçalhos `sub1` a `sub4`, na posição em que aparecem.')
gravar(a, s)

# ---------------------------------------------------------------- 4167/2009: dois atos no portal
a = 'decreto-estadual-4167-2009'
s = ler(a)
s = nota(s, 'O portal tem dois atos "Decreto 4167 - 20 de Janeiro de 2009": o codAto 50220, com o texto (DIOE nº 7897, de 26/01/2009), e o codAto 53558, publicado no DIOE nº 7893, de 20/01/2009, '
         'só com o nome do governador. O texto aqui é o do codAto 50220, que é o da fila.')
gravar(a, s)

# ---------------------------------------------------------------- 10855 e 10856/2014: Lei 12.243 de 1998 (o 10855 traz 1988)
a = 'decreto-estadual-10855-2014'
s = ler(a)
s = troca(s, '[[lei-estadual-12243-1988|Lei Estadual nº 12.243 de 31 de junho de 1988]]', '[[lei-estadual-12243-1998|Lei Estadual nº 12.243 de 31 de junho de 1988]]')
s = recita(s, a)
s = nota(s, 'Preâmbulo: "Lei Estadual nº 12.243 de 31 de junho de 1988": o ano certo é 1998 (a lei está na faixa de numeração de 1998, como a [[lei-estadual-12248-1998|Lei 12.248/1998]]) e junho não tem dia 31. '
         'Grafia do original mantida; o link aponta para a Lei 12.243/1998.')
gravar(a, s)
a = 'decreto-estadual-10856-2014'
s = ler(a)
s = nota(s, 'Preâmbulo: "Lei Estadual nº 12.243, de 31 de junho de 1998": junho não tem dia 31; grafia do original mantida.')
gravar(a, s)

# ---------------------------------------------------------------- 1589/2015
a = 'decreto-estadual-1589-2015'
s = ler(a)
s = nota(s, 'O [[decreto-estadual-9659-2018|Decreto 9.659/2018]] (fora da base) revoga só o inciso I do art. 2º e altera o parágrafo único desse artigo, segundo a fila: '
         'o decreto continua vigente nas demais partes (o cabeçalho do SIA diz "Revogado", mas a revogação é parcial). Grafia do original: "art. 3.º" no [[#art1_par1u|parágrafo único do art. 1º]].')
gravar(a, s)

# ---------------------------------------------------------------- 11684/2014 (Itaqui) revoga o Decreto 11.136/2014 e é compilado no 1.454/1999
a = 'decreto-estadual-11684-2014'
s = ler(a)
s = fm_add(s, 'revoga', 'decreto-estadual-11136-2014')
s = nota(s, '[[#art6_cpt|Art. 6º]]: revoga o [[decreto-estadual-11136-2014|Decreto 11.136/2014]] (fora da base). O [[#art4_cpt|art. 4º, caput]] começa com "Art. 4º" repetido no texto ("Art. 4º O art. 12 ..."), como no portal.')
gravar(a, s)

a = 'decreto-estadual-1454-1999'
s = ler(a)
R = lambda n: f'[[decreto-estadual-11684-2014#{n}|Decreto 11684 de 18/07/2014]]'
t7 = quote('decreto-estadual-11684-2014', 'art1_cpt_alt1')
t8 = quote('decreto-estadual-11684-2014', 'art2_cpt_alt1')
t9 = quote('decreto-estadual-11684-2014', 'art3_cpt_alt1')
t12 = quote('decreto-estadual-11684-2014', 'art4_cpt_alt1')
cab7, par7 = re.match(r'Art\. 7º\s*-\s*(.*?)\s+Parágrafo único\s*-\s*(.*)$', t7).groups()
cab8, par8 = re.match(r'Art\. 8º\s*-\s*(.*?)\s+Parágrafo único\s*-\s*(.*)$', t8).groups()
par9 = re.match(r'Art\. 9º\.+\s*Parágrafo único\s*-\s*(.*)$', t9).group(1)
cab12 = re.match(r'Art\. 12\s*-\s*(.*)$', t12).group(1)
par7, par8, par9, cab12 = (re.sub(r'\s*”\.?$', '.', x) for x in (par7, par8, par9, cab12))
s, v7 = troca_dispositivo(s, 'art7_cpt', cab7, anot('decreto-estadual-11684-2014', 'art1_cpt', 'Decreto 11684 de 18/07/2014'))
s = insere_depois(s, 'art7_cpt', f'\n**Art. 7º, parágrafo único** {{#art7_par1u}} #incluido {par7} ' + anot('decreto-estadual-11684-2014', 'art1_cpt', 'Decreto 11684 de 18/07/2014', 'Incluído'))
s, v8 = troca_dispositivo(s, 'art8_cpt', cab8, anot('decreto-estadual-11684-2014', 'art2_cpt', 'Decreto 11684 de 18/07/2014'))
s, v8p = troca_dispositivo(s, 'art8_par1u', par8, anot('decreto-estadual-11684-2014', 'art2_cpt', 'Decreto 11684 de 18/07/2014'))
s, v9p = troca_dispositivo(s, 'art9_par1u', par9, anot('decreto-estadual-11684-2014', 'art3_cpt', 'Decreto 11684 de 18/07/2014'))
s, v12 = troca_dispositivo(s, 'art12_cpt', cab12, anot('decreto-estadual-11684-2014', 'art4_cpt', 'Decreto 11684 de 18/07/2014'))
s = fm_add(s, 'alterado_por', 'decreto-estadual-11684-2014')
s = recita(s, a)
s = historico(s, [f'| [[decreto-estadual-11684-2014|Decreto 11684/2014]] | [[#art7_cpt|Art. 7º, caput]] e [[#art7_par1u|parágrafo único]] | nova redação (o parágrafo único passa a ser dispositivo próprio) |',
                  f'| [[decreto-estadual-11684-2014|Decreto 11684/2014]] | [[#art8_cpt|Art. 8º, caput]] e [[#art8_par1u|parágrafo único]] | nova redação |',
                  f'| [[decreto-estadual-11684-2014|Decreto 11684/2014]] | [[#art9_par1u|Art. 9º, parágrafo único]] | nova redação |',
                  f'| [[decreto-estadual-11684-2014|Decreto 11684/2014]] | [[#art12_cpt|Art. 12, caput]] | nova redação |',
                  f'| [[decreto-estadual-11684-2014|Decreto 11684/2014]] | Tabelas I, II e III e Mapa | substituídos (não transcritos) |'])
s = nota(s, 'Compilado o [[decreto-estadual-11684-2014|Decreto 11.684/2014]] (arts. 1º a 5º). Redações anteriores (SIA): '
         f'art. 7º, caput (com o parágrafo único dentro do caput): "{v7}"; art. 8º, caput: "{v8}"; art. 8º, parágrafo único: "{v8p}"; '
         f'art. 9º, parágrafo único: "{v9p}"; art. 12: "{v12}". O art. 5º do 11.684 substituiu as Tabelas I, II e III e o Mapa: as tabelas novas não estão no portal e as antigas, que o SIA também não traz, não foram transcritas.')
gravar(a, s)

# ---------------------------------------------------------------- 11660/2014: o conversor engoliu os arts. 2º e 3º na citação
a = 'decreto-estadual-11660-2014'
s = ler(a)
m = re.search(r'^> \*\*Nova redação[^\n]*\{#art1_cpt_alt1\}\n(?:>[^\n]*\n)+', s, re.M)
assert m
alin_h = 'ZES – Zona Especial de Serviços: Compreende áreas marginais ao Contorno Leste, delimitadas em mapa, com potencial para implantação de atividades terciárias não poluidoras.'
novo = ('> **Nova redação – Decreto Estadual nº 2.200, de 12 de junho de 2000, art. 3º** {#art1_cpt_alt1}\n'
        f'> “Art. 3º .............................. II ........................................ h) {alin_h}”\n\n'
        '###### Art. 2º {#art2}\n\n'
        '**Art. 2º, caput** {#art2_cpt} Ficam alterados os anexos II e III, bem como o Mapa, todos do [[decreto-estadual-2200-2000|Decreto nº 2.200, de 12 de junho de 2.000]], '
        'passando a vigorar as Tabelas e Mapa anexos a este Decreto.\n\n'
        '###### Art. 3º {#art3}\n\n'
        '**Art. 3º, caput** {#art3_cpt} Este Decreto entrará em vigor na data de sua publicação.\n')
s = s[:m.start()] + novo + s[m.end():]
s = nota(s, 'No portal os arts. 2º e 3º vêm sem aspas de fechamento, em continuação ao texto da alínea h; o conversor os tinha engolido na citação. Foram separados como artigos do decreto.')
gravar(a, s)

a = 'decreto-estadual-2200-2000'
s = ler(a)
L = '[[decreto-estadual-11660-2014#art1_cpt|Decreto 11660 de 15/07/2014]]'
s = insere_depois(s, 'art3_cpt_inc2_alig', f'  - **Art. 3º, caput, inciso II, alínea "h"** {{#art3_cpt_inc2_alih}} #incluido {alin_h} *(Incluído pelo {L})*')
s = fm_add(s, 'alterado_por', 'decreto-estadual-11660-2014')
s = recita(s, a)
s = historico(s, ['| [[decreto-estadual-11660-2014|Decreto 11660/2014]] | [[#art3_cpt_inc2_alih|Art. 3º, caput, inciso II, alínea "h"]] | incluída |',
                  '| [[decreto-estadual-11660-2014|Decreto 11660/2014]] | Anexos II e III e Mapa | substituídos (não transcritos) |'])
s = nota(s, 'Compilado o [[decreto-estadual-11660-2014|Decreto 11.660/2014]]: alínea "h" (ZES) do inciso II do art. 3º. O art. 2º do 11.660 substituiu os anexos II e III e o Mapa; '
         'as tabelas novas não estão no portal e os anexos originais não constam do SIA, então nenhum dos dois foi transcrito.')
gravar(a, s)

# ---------------------------------------------------------------- revogações e alterações a registrar nas normas citadas
a = 'decreto-estadual-10499-2022'
s = ler(a)
s = nota(s, 'Revoga o [[decreto-estadual-745-2015|Decreto 745/2015]] (fora da base). O texto cita anexo(s) que o portal não traz (não transcritos).')
gravar(a, s)
a = 'decreto-estadual-11515-2018'
s = ler(a)
s = nota(s, 'Revoga o [[decreto-estadual-2711-2015|Decreto 2.711/2015]] (fora da base). Regulamenta a [[lei-estadual-18295-2014|Lei 18.295/2014]] (Programa de Regularização Ambiental).')
gravar(a, s)

# ---------------------------------------------------------------- tags revisadas
TAGS = {
    'lei-estadual-13448-2002': 'auditoria, potencial-poluidor, relatorio',
    'decreto-estadual-10266-2014': 'area-umida, app',
    'decreto-estadual-10499-2022': 'manancial, regiao-metropolitana, parcelamento-solo, zoneamento',
    'decreto-estadual-10855-2014': 'zoneamento, uso-solo, parcelamento-solo',
    'decreto-estadual-10856-2014': 'zoneamento, uso-solo, parcelamento-solo',
    'decreto-estadual-11515-2018': 'pra, car, reserva-legal, app, termo-compromisso, regularizacao, imovel-rural',
    'decreto-estadual-11660-2014': 'zoneamento, apa, manancial, unidade-conservacao',
    'decreto-estadual-11684-2014': 'zoneamento, manancial, parcelamento-solo',
    'decreto-estadual-140-2015': 'empreendimento-rodoviario',
    'decreto-estadual-1562-2011': 'utilidade-publica, porto, app',
    'decreto-estadual-1589-2015': 'bacia-hidrografica, recursos-hidricos',
    'decreto-estadual-1591-2015': 'incentivo, programa-ambiental, vegetacao-nativa',
    'decreto-estadual-2076-2003': 'auditoria',
    'decreto-estadual-2458-2000': 'empreendimento-rodoviario, orgao-gestor',
    'decreto-estadual-4167-2009': 'coleta-seletiva, residuo-solido',
    'decreto-estadual-4333-1988': 'empreendimento-rodoviario',
    'decreto-estadual-4336-2009': 'poder-publico',
    'decreto-estadual-4435-2016': 'manancial, regiao-metropolitana, zoneamento',
}
for a, t in TAGS.items():
    s = ler(a)
    s = re.sub(r'^tags: .*$', 'tags: [' + t + ']', s, count=1, flags=re.M)
    gravar(a, s)
print('tags ok')

# ---------------------------------------------------------------- consultas/uso-normas.csv e ambitos.json
B = os.path.join(RAIZ, 'consultas') + os.sep
T_ = 'padrão: fora de ambitos.json (transversal)'
S_ = 'setorial em ambitos.json'
USO = {
    'lei-estadual-13448-2002': ('norma', 'auditoria ambiental compulsoria', S_),
    'decreto-estadual-10266-2014': ('dispositivo', '', T_),
    'decreto-estadual-10499-2022': ('norma', 'mananciais da regiao metropolitana de curitiba | area de interesse de manancial', S_),
    'decreto-estadual-10855-2014': ('norma', 'guaratuba | zoneamento de guaratuba | litoral do parana', S_),
    'decreto-estadual-10856-2014': ('norma', 'matinhos | zoneamento de matinhos | litoral do parana', S_),
    'decreto-estadual-11515-2018': ('ambos', '', T_),
    'decreto-estadual-11660-2014': ('norma', 'apa do irai | zoneamento da apa do irai', S_),
    'decreto-estadual-11684-2014': ('norma', 'itaqui | utp do itaqui | mananciais da rmc', S_),
    'decreto-estadual-140-2015': ('norma', 'taxa de fiscalizacao | faixa de dominio | der', S_),
    'decreto-estadual-1562-2011': ('norma', 'porto de paranagua | area portuaria | intervencao em app', S_),
    'decreto-estadual-1589-2015': ('norma', 'rio iguacu | revitalizacao do rio iguacu', S_),
    'decreto-estadual-1591-2015': ('norma', 'pagamento por servicos ambientais | biocredito', S_),
    'decreto-estadual-2076-2003': ('norma', 'auditoria ambiental compulsoria', S_),
    'decreto-estadual-2458-2000': ('norma', 'der | departamento de estradas de rodagem', S_),
    'decreto-estadual-4167-2009': ('norma', 'coleta seletiva na administracao publica estadual', S_),
    'decreto-estadual-4333-1988': ('norma', 'faixa de dominio | rodovia estadual | der', S_),
    'decreto-estadual-4336-2009': ('norma', 'doacao de bens moveis | der', S_),
    'decreto-estadual-4435-2016': ('norma', 'area de interesse de mananciais | mananciais da regiao metropolitana de curitiba', S_),
}
AMB = {
    'lei-estadual-13448-2002': ['auditoria ambiental compulsoria'],
    'decreto-estadual-10499-2022': ['manancial da rmc', 'area de manancial'],
    'decreto-estadual-10855-2014': ['guaratuba', 'zoneamento do litoral'],
    'decreto-estadual-10856-2014': ['matinhos', 'zoneamento do litoral'],
    'decreto-estadual-11660-2014': ['apa do irai', 'zoneamento da apa do irai'],
    'decreto-estadual-11684-2014': ['itaqui', 'manancial da rmc'],
    'decreto-estadual-140-2015': ['faixa de dominio de rodovia', 'taxa de fiscalizacao de faixa de dominio'],
    'decreto-estadual-1562-2011': ['porto de paranagua', 'area portuaria'],
    'decreto-estadual-1589-2015': ['rio iguacu', 'revitalizacao do rio iguacu'],
    'decreto-estadual-1591-2015': ['pagamento por servicos ambientais', 'biocredito'],
    'decreto-estadual-2076-2003': ['auditoria ambiental compulsoria'],
    'decreto-estadual-2458-2000': ['departamento de estradas de rodagem'],
    'decreto-estadual-4167-2009': ['coleta seletiva da administracao publica estadual'],
    'decreto-estadual-4333-1988': ['faixa de dominio de rodovia', 'rodovia estadual'],
    'decreto-estadual-4336-2009': ['doacao de bens moveis'],
    'decreto-estadual-4435-2016': ['area de manancial', 'manancial da rmc'],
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
