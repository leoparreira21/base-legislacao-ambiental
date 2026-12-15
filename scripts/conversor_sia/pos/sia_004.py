# Edições manuais do lote sia-004, aplicadas depois do conversor.
# Uso: sia.py <arquivos do lote> --forcar && python scripts/conversor_sia/pos/sia_004.py
# (só depois de reconverter: as trocas exigem o texto recém-gerado pelo conversor).
# Também compila alterações em normas de lotes anteriores (decreto-estadual-1502-1992, 1654-1992,
# 4466-2001 e 6314-2006): rodar uma vez só sobre elas, ou restaurá-las do git antes de repetir.
import os, re, sys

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
    """Acrescenta linhas à tabela de histórico (cria a seção antes das notas, se faltar)."""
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


D884 = '[[decreto-estadual-884-1995|Decreto nº 884/1995]]'

# ---------------------------------------------------------------- 809/1999: nova redação integral pelo Decreto 6.314/2006
# O 6.314 dá nova redação a todo o 809 (arts. 1º a 11, com renumeração). O texto compilado é o da nova redação.
_campos = sia.campos


def _linhas_6314():
    it = [r for r in sia.ler_fila() if r['arquivo'] == 'decreto-estadual-6314-2006'][0]
    ls = _campos(sia.baixar(it['link']))['linhas']
    i = next(k for k, l in enumerate(ls) if re.match(r'^[“"]\s*Art\.\s*1', l))
    j = next(k for k in range(i, len(ls)) if re.search(r'contrário\.?\s*[”"]\s*$', ls[k]))
    nova = ls[i:j + 1]
    nova[0] = re.sub(r'^[“"]\s*', '', nova[0])
    nova[-1] = re.sub(r'\s*[”"]\s*$', '', nova[-1])
    return nova


def _campos_809(pagina):
    c = _campos(pagina)
    ls = c['linhas']
    if any('Guarituba' in l for l in ls) and any(l.startswith('Art. 14') for l in ls):
        i = next(k for k, l in enumerate(ls) if re.match(r'^Art\.\s*1', l))
        j = next(k for k, l in enumerate(ls) if re.match(r'^(Curitiba|Pal[áa]cio)', l))
        c['linhas'] = ls[:i] + _linhas_6314() + ls[j:]
    return c


sia.campos = _campos_809
item809 = [r for r in sia.ler_fila() if r['arquivo'] == 'decreto-estadual-809-1999'][0]
sia.converter(item809, forcar=True)
sia.campos = _campos

a = 'decreto-estadual-809-1999'
s = ler(a)
D6314 = '[[decreto-estadual-6314-2006#art1|Decreto nº 6.314/2006]]'
s = re.sub(r'^(###### Art\. [^{]+\{#art\d+\})\n',
           lambda m: m.group(1) + f'\nAlterações: {D6314} (nova redação de todo o decreto)\nTags: #redacao-alterada\n', s, flags=re.M)
# artigos do texto original que deixaram de existir com a nova redação (o original tinha 14 artigos)
rev = ''.join(f'###### Art. {n} {{#art{n}}}\n\n**Art. {n}, caput** {{#art{n}_cpt}} #revogado *(Suprimido pela nova redação dada pelo {D6314})*\n\n' for n in (12, 13, 14))
s = troca(s, '\n---\n\n**Fecho**', '\n' + rev.rstrip('\n') + '\n\n---\n\n**Fecho**')
s = troca(s, 'situacao: vigente\n', 'situacao: vigente\ntexto: compilado (atualizado até o Decreto nº 6.314/2006)\n')
s = historico(s, ['| [[decreto-estadual-6314-2006\\|Decreto nº 6.314/2006]] | Todo o decreto (arts. 1º a 11) | Nova redação, com renumeração; os arts. 12 a 14 do texto original deixaram de existir |'])
s = nota(s, 'Texto compilado: o Decreto nº 6.314/2006 deu nova redação a todo este decreto ("passa a vigorar com a seguinte redação"), em 11 artigos. O texto acima é o da nova redação, tirado do SIA (cadastro do 6.314). O texto original, de 14 artigos, tinha as Zonas de Ocupação Orientada III a V em artigos próprios (arts. 8º a 10); com a renumeração, os IDs art8 a art11 passaram a designar os dispositivos da nova redação, e art12 a art14 ficaram marcados como suprimidos. O texto original continua no histórico do git e no SIA.')
gravar(a, s)

a = 'decreto-estadual-6314-2006'
s = ler(a)
s = troca(s, '> **Nova redação – Decreto Estadual nº809, de 31 de maio de 1999, art. 1º** {#art1_cpt_alt1}',
          '> **Nova redação de todo o [[decreto-estadual-809-1999|Decreto nº 809/1999]] (arts. 1º a 11)** {#art1_cpt_alt1}')
gravar(a, s)

# ---------------------------------------------------------------- 808/1999: art. 7º e Tabelas II e III (Decreto 4.466/2001)
a = 'decreto-estadual-808-1999'
s = ler(a)
D4466 = '[[decreto-estadual-4466-2001#art1|Decreto nº 4.466/2001]]'
velho = ('Zona de Ocupação Orientada III - áreas de média densidade de ocupação, onde poderá ocorrer acréscimo de potencial construtivo. '
         'Esse acréscimo será concedido em 5% da área líquida dos lotes, com coeficiente de aproveitamento máximo equivalente a 0,7 em lotes '
         'superiores a 2.000 m², desde que apresentado plano de urbanização do imóvel; sendo que nos 95% restantes da área é permitida a '
         'subdivisão em fração média de 2.000 m² e lote mínimo de 700 m².')
novo = ('Zona de Ocupação Orientada III - Áreas de média densidade de ocupação, onde poderá ocorrer acréscimo de potencial construtivo. '
        'Esse acréscimo será concedido em 5% da área líquida do loteamento, com coeficiente de aproveitamento permissível equivalente a 1,0 (um) '
        'em lotes superiores a 2.000 m². Para habitação coletiva com unidades habitacionais superiores a 150 m² será permissível coeficiente de '
        'aproveitamento equivalente a 1,5 (um e meio), em lotes superiores a 2.000 m². Esses acréscimos de potencial construtivo estão '
        'condicionados à apresentação do plano de urbanização do imóvel, sendo que nos 95% restantes da área é permitida a subdivisão em fração '
        f'média de 2.000 m² e lote mínimo de 700 m². *(Redação dada pelo {D4466})*')
s = troca(s, velho, novo)
s = troca(s, '**Art. 7º, caput** {#art7_cpt} ', '**Art. 7º, caput** {#art7_cpt} #redacao-alterada ')
s = troca(s, '###### Art. 7º {#art7}\n', f'###### Art. 7º {{#art7}}\nAlterações: [[decreto-estadual-4466-2001|Decreto nº 4.466/2001]] (nova redação do trecho da Zona de Ocupação Orientada III)\n')
s = troca(s, '###### Art. 10 {#art10}\n', '###### Art. 10 {#art10}\nAlterações: [[decreto-estadual-4466-2001|Decreto nº 4.466/2001]] (nova redação das Tabelas II e III anexas, arts. 3º e 4º; as tabelas não estão no SIA)\n')
s = troca(s, 'situacao: vigente\n', 'situacao: vigente\ntexto: compilado (atualizado até o Decreto nº 4.466/2001)\n')
s = historico(s, [
    '| [[decreto-estadual-4466-2001\\|Decreto nº 4.466/2001]] | [[#art7\\|Art. 7º (Zona de Ocupação Orientada III)]] | Nova redação |',
    '| [[decreto-estadual-4466-2001\\|Decreto nº 4.466/2001]] | [[#art10\\|Tabelas II e III anexas (art. 10)]] | Nova redação (texto no próprio Decreto 4.466/2001, arts. 3º e 4º) |',
])
s = nota(s, 'As Tabelas I, II e III citadas no art. 10 e a carta planimétrica não estão no SIA. As Tabelas II e III têm nova redação no Decreto nº 4.466/2001 (arts. 3º e 4º), onde estão transcritas como vêm no SIA.')
gravar(a, s)

a = 'decreto-estadual-4466-2001'
s = ler(a)
s = troca(s, '> **Nova redação – Decreto nº 808, de 31 de maio de 1999, art. 7º** {#art1_cpt_alt1}',
          '> **Nova redação – [[decreto-estadual-808-1999#art7|Decreto nº 808/1999, art. 7º (Zona de Ocupação Orientada III)]]** {#art1_cpt_alt1}')
s = troca(s, '> **Nova redação – Decreto nº 808, de 31 de maio de 1999** {#art3_cpt_alt1}',
          '> **Nova redação – [[decreto-estadual-808-1999#art10|Decreto nº 808/1999, Tabela 02 anexa]]** {#art3_cpt_alt1}')
s = troca(s, '> **Nova redação – Decreto nº 808, de 31 de maio de 1999** {#art4_cpt_alt1}',
          '> **Nova redação – [[decreto-estadual-808-1999#art10|Decreto nº 808/1999, Tabela 03 anexa]]** {#art4_cpt_alt1}')
gravar(a, s)

# ---------------------------------------------------------------- 884/1995: links, tabela DE/PARA, relações
a = 'decreto-estadual-884-1995'
s = ler(a)
s = troca(s, 'alterado pelo Decreto nº 1.654, de 20 de outubro do mesmo ano, passa a ser a seguinte: DE PARA Diretoria Técnico - Científica '
             'Diretoria de Biodiversidade e Áreas Protegidas Diretoria de Fiscalização e Licenciamento Diretoria de Controle de Recursos Ambientais '
             'Diretoria de Informações Ambientais Diretoria de Desenvolvimento Florestal Diretoria Administrativa – Financeira Diretoria Administrativo - Financeira',
          'alterado pelo [[decreto-estadual-1654-1992|Decreto nº 1.654, de 20 de outubro do mesmo ano]], passa a ser a seguinte:\n\n'
          '| DE | PARA |\n|---|---|\n'
          '| Diretoria Técnico - Científica | Diretoria de Biodiversidade e Áreas Protegidas |\n'
          '| Diretoria de Fiscalização e Licenciamento | Diretoria de Controle de Recursos Ambientais |\n'
          '| Diretoria de Informações Ambientais | Diretoria de Desenvolvimento Florestal |\n'
          '| Diretoria Administrativa – Financeira | Diretoria Administrativo - Financeira |')
s = troca(s, 'conforme previsto no art. [[#art4|4º]], item III, do Regulamento',
          'conforme previsto no art. [[decreto-estadual-1502-1992#anexo1_art4_cpt_inc3|4º, item III]], do Regulamento')
s = troca(s, '> **Nova redação – Decreto nº 1.502, de 04 de agosto de 1992, art. 9º** {#art3_cpt_alt1}',
          '> **Nova redação – [[decreto-estadual-1502-1992#anexo1_art9|Regulamento do IAP (Decreto nº 1.502/1992), art. 9º]]** {#art3_cpt_alt1}')
s = fm_add(s, 'altera', 'decreto-estadual-1654-1992')
s = re.sub(r'^tags: .*$', 'tags: []', s, count=1, flags=re.M)
s = nota(s, 'O art. 1º remete ao "art. 49, item III" do Regulamento do IAP, que não tem art. 49; a lista de diretorias está no art. 4º, item III. Provável erro de digitação ("49" por "4º").')
s = nota(s, 'A tabela "DE / PARA" do art. 1º vem no SIA em linha corrida; foi montada em duas colunas, na ordem do texto.')
s = nota(s, 'Erro de concordância no original, mantido: "O Instituto Ambiental do Paraná serão administrado" (art. 3º).')
gravar(a, s)

# 1502/1992: art. 9º (nova redação e revogação do parágrafo único) e art. 4º, III (denominações)
a = 'decreto-estadual-1502-1992'
s = ler(a)
m = re.search(r'(\*\*Anexo, Art\. 9º, caput\*\* \{#anexo1_art9_cpt\} #redacao-alterada ).*$', s, re.M)
s = s[:m.start()] + m.group(1) + ('O Instituto Ambiental do Paraná serão administrado por uma Diretoria com funções executivas composta de 5 (cinco) membros, '
                                  'sendo, um Diretor-Presidente, um Diretor Administrativo-Financeira, um Diretor de Biodiversidade e Áreas Protegidas, '
                                  'um Diretor de Controle de Recursos Ambientais e um Diretor de Desenvolvimento Florestal, os quais serão nomeados pelo '
                                  'Governador do Estado. *(Redação dada pelo [[decreto-estadual-884-1995#art3|Decreto nº 884/1995]])*') + s[m.end():]
m = re.search(r'^\*\*Anexo, Art\. 9º, parágrafo único\*\* \{#anexo1_art9_par1u\} .*$', s, re.M)
s = s[:m.start()] + ('**Anexo, Art. 9º, parágrafo único** {#anexo1_art9_par1u} #revogado '
                     '*(Revogado pelo [[decreto-estadual-884-1995#art3|Decreto nº 884/1995]])*') + s[m.end():]
s = troca(s, 'Alterações: [[decreto-estadual-1654-1992|Decreto nº 1.654/1992]] (nova redação: caput e parágrafo único)',
          f'Alterações: [[decreto-estadual-1654-1992|Decreto nº 1.654/1992]] (nova redação: caput e parágrafo único); {D884} (nova redação do caput; revogado o parágrafo único)')
s = troca(s, 'Alterações: [[decreto-estadual-1654-1992|Decreto nº 1.654/1992]] (nova redação: caput, inciso III e itens 1 a 3)',
          f'Alterações: [[decreto-estadual-1654-1992|Decreto nº 1.654/1992]] (nova redação: caput, inciso III e itens 1 a 3); {D884} '
          '(novas denominações das diretorias do inciso III: Técnico-Científica → Biodiversidade e Áreas Protegidas; Fiscalização e Licenciamento → '
          'Controle de Recursos Ambientais; Informações Ambientais → Desenvolvimento Florestal; Administrativa-Financeira → Administrativo-Financeira; '
          'a Diretoria Jurídica volta a ser Procuradoria Jurídica)')
for id_ in ('anexo1_art4_cpt_inc3', 'anexo1_art4_cpt_inc3_ite3'):
    m = re.search(r'^.*\{#' + id_ + r'\} .*$', s, re.M)
    s = s[:m.end()] + ' *(Denominações das diretorias alteradas pelo [[decreto-estadual-884-1995#art1|Decreto nº 884/1995]], arts. 1º e 2º)*' + s[m.end():]
s = troca(s, 'texto: compilado (atualizado até o Decreto nº 1.654/1992)', 'texto: compilado (atualizado até o Decreto nº 884/1995)')
s = fm_add(s, 'alterado_por', 'decreto-estadual-884-1995')
s = historico(s, [
    '| [[decreto-estadual-884-1995\\|Decreto nº 884/1995]] | [[#anexo1_art4_cpt_inc3\\|Regulamento, art. 4º, III]] | Novas denominações das diretorias (arts. 1º e 2º do 884); o texto do inciso não foi reescrito |',
    '| [[decreto-estadual-884-1995\\|Decreto nº 884/1995]] | [[#anexo1_art9\\|Regulamento, art. 9º]] | Nova redação do caput; revogação do parágrafo único |',
])
s = nota(s, 'Decreto nº 884/1995: o art. 1º muda só a denominação das diretorias do art. 4º, III (tabela "DE / PARA"), sem dar nova redação ao inciso; o texto do inciso ficou como estava, com a anotação. O art. 2º revoga o Decreto 1.654/1992 nas partes que tratam da Diretoria Jurídica, que volta a ser Procuradoria Jurídica.')
gravar(a, s)

a = 'decreto-estadual-1654-1992'
s = ler(a)
s = fm_add(s, 'alterado_por', 'decreto-estadual-884-1995')
s = nota(s, 'Revogado em parte pelo [[decreto-estadual-884-1995#art2|Decreto nº 884/1995]] (art. 2º): "nas partes em que a ela [Diretoria Jurídica] se referem". As novas redações do art. 9º do Regulamento do IAP foram, por sua vez, substituídas pelo art. 3º do mesmo Decreto 884/1995.')
gravar(a, s)

# ---------------------------------------------------------------- 6390/2006: inciso II do art. 3º vem depois do § 1º
a = 'decreto-estadual-6390-2006'
s = ler(a)
s = troca(s, '- **Art. 3º, § 1º, inciso II** {#art3_par1_inc2} ', '- **Art. 3º, caput, inciso II** {#art3_cpt_inc2} ')
s = nota(s, 'No art. 3º, a ordem no SIA é: inciso I, § 1º, inciso II, § 2º (cada parágrafo explica o inciso anterior). A ordem foi mantida; o inciso II pertence ao caput (ID `art3_cpt_inc2`).')
gravar(a, s)

# ---------------------------------------------------------------- 974/1991
a = 'decreto-estadual-974-1991'
s = ler(a)
s = nota(s, 'No art. 1º, o SIA passa do "Parágrafo 1º" ao "Parágrafo 3º", sem § 2º. As fórmulas do § 3º vêm no SIA quebradas em linhas soltas (numerador, denominador, índices) e foram mantidas como estão; conferir na publicação oficial.')
gravar(a, s)

# ---------------------------------------------------------------- tags revisadas
UC = 'unidade-conservacao'
TAGS = {
    'decreto-estadual-6390-2006': 'abastecimento, bacia-hidrografica, captacao, karst, manancial, regiao-metropolitana',
    'decreto-estadual-669-2003': 'desapropriacao',
    'decreto-estadual-6706-2002': 'apa, manancial, regiao-metropolitana, unidade-conservacao, uso-solo, zoneamento',
    'decreto-estadual-7456-1990': 'arie, unidade-conservacao',
    'decreto-estadual-808-1999': 'manancial, parcelamento-solo, regiao-metropolitana, uso-solo, zoneamento',
    'decreto-estadual-809-1999': 'manancial, parcelamento-solo, regiao-metropolitana, uso-solo, zoneamento',
    'decreto-estadual-952-1999': 'biodiversidade',
    'decreto-estadual-974-1991': 'icms-ecologico, manancial, unidade-conservacao',
}
for a, t in TAGS.items():
    s = ler(a)
    s = re.sub(r'^tags: .*$', 'tags: [' + t + ']', s, count=1, flags=re.M)
    gravar(a, s)
print('tags ok')

# ---------------------------------------------------------------- consultas/uso-normas.csv e ambitos.json
import csv, io, json  # noqa: E402
B = os.path.join(RAIZ, 'consultas') + os.sep
N_ = 'incluída na conversão'
T_ = 'padrão: fora de ambitos.json (transversal)'
USO = {
    'decreto-estadual-6390-2006': ('norma', 'areas de interesse de mananciais da rmc | mananciais de abastecimento publico | aquifero karst', N_),
    'decreto-estadual-6537-2006': ('norma', 'parque estadual de santa clara | candoi | foz do jordao | pinhao', N_),
    'decreto-estadual-6538-2006': ('norma', 'monumento natural gruta da lancinha | rio branco do sul', N_),
    'decreto-estadual-6594-1990': ('norma', 'floresta estadual do passa dois | lapa', N_),
    'decreto-estadual-6595-1990': ('norma', 'reserva biologica de sao camilo | palotina', N_),
    'decreto-estadual-669-2003': ('norma', '', T_),
    'decreto-estadual-6706-2002': ('norma', 'apa do piraquara | zoneamento ecologico-economico da apa do piraquara', N_),
    'decreto-estadual-7300-1990': ('norma', 'parque estadual pico do marumbi | morretes', N_),
    'decreto-estadual-7301-1990': ('norma', 'parque estadual agudo da cotia | antonina', N_),
    'decreto-estadual-7302-1990': ('norma', 'parque estadual da graciosa | morretes', N_),
    'decreto-estadual-7456-1990': ('norma', 'arie | area de relevante interesse ecologico | imoveis do itcf', N_),
    'decreto-estadual-808-1999': ('norma', 'utp de pinhais | pinhais', N_),
    'decreto-estadual-809-1999': ('norma', 'utp do guarituba | guarituba | piraquara', N_),
    'decreto-estadual-884-1995': ('dispositivo', '', T_),
    'decreto-estadual-952-1999': ('norma', 'rede da biodiversidade | unidade de gerenciamento do programa', N_),
    'decreto-estadual-974-1991': ('ambos', 'icms ecologico | mananciais de abastecimento | unidades de conservacao', 'setorial em ambitos.json'),
    'lei-estadual-10247-1993': ('dispositivo', '', T_),
}
AMB = {'decreto-estadual-974-1991': ['icms ecologico', 'repasse de icms por mananciais', 'repasse de icms por unidades de conservacao']}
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
