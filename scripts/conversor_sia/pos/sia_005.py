# Edições manuais do lote sia-005, aplicadas depois dos conversores.
# Uso (na raiz, com SIA_CACHE apontando para o cache do portal e do SIA):
#   python scripts/conversor_sia/portal.py <normas do lote com texto no portal> --forcar
#   python scripts/conversor_sia/sia.py lei-estadual-13039-2001 lei-complementar-estadual-59-1991 lei-estadual-9491-1990 --forcar
#   python scripts/conversor_sia/pos/sia_005.py
# As três do sia.py estão revogadas por inteiro: o portal só mostra a anotação de revogação, sem o texto.
# Também compila alterações no decreto-estadual-974-1991 (lote sia-004): rodar uma vez só sobre ele,
# ou restaurá-lo do git antes de repetir.
import html as _html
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
    """Refaz `cita` a partir dos links do corpo (depois do frontmatter)."""
    corpo = s.split('\n---\n', 1)[1]
    cita = set(re.findall(r'\[\[([a-z0-9-]+)[#|\]]', corpo)) - {arquivo}
    return fm_set(s, 'cita', sia.fm_list(cita))


def revogar(s, por, texto_nota):
    s = fm_set(s, 'situacao', 'revogada')
    s = fm_add(s, 'revogado_por', por)
    return nota(s, texto_nota)


L249 = '[[lei-complementar-estadual-249-2022|Lei Complementar 249 de 23/08/2022]]'

# ---------------------------------------------------------------- 10671/1993: anotação do portal dentro da nova redação
a = 'lei-estadual-10671-1993'
s = ler(a)
s = troca(s, '(Redação dada pela Lei 15677 de 23/11/2007)', '*(Redação dada pela [[lei-estadual-15677-2007|Lei 15677 de 23/11/2007]])*')
s = fm_add(s, 'alterado_por', 'lei-estadual-15677-2007')
s = nota(s, 'Anotação do portal no fim da nova redação do art. 4º da [[lei-estadual-10233-1992|Lei 10.233/1992]]: "(Redação dada pela Lei 15677 de 23/11/2007)". '
         'A [[lei-estadual-15677-2007|Lei 15.677/2007]] (fora da base) "dá nova redação ao inciso I, do art. 4º, da Lei nº 10.671/93": a remissão está errada, '
         'porque a Lei 10.671/1993 só tem dois artigos; o inciso é do art. 4º da Lei 10.233/1992, na redação dada por esta Lei. '
         'Além disso, a [[lei-estadual-15431-2007|Lei 15.431/2007]], de janeiro do mesmo ano, já tinha dado nova redação ao art. 4º da Lei 10.233/1992, sem incisos '
         '(o portal anota os incisos I e II como revogados por ela). A situação do inciso I depois da Lei 15.677/2007 não está clara: conferir no Diário Oficial.')
gravar(a, s)

# ---------------------------------------------------------------- 12684/1999: súmula com o ano errado do Decreto 4.404
a = 'lei-estadual-12684-1999'
s = ler(a)
s = troca(s, '[[decreto-estadual-4404-1998|Decreto nº 4.404/98]]', '[[decreto-estadual-4404-1988|Decreto nº 4.404/98]]')
s = recita(s, a)
s = nota(s, 'Súmula: "Decreto nº 4.404/98", mas o [[#art1_cpt|art. 1º]] cita o "Decreto nº 4.404, de 13 de dezembro de 1988", que é o que criou a Floresta Estadual Metropolitana. '
         'O link da súmula aponta para o [[decreto-estadual-4404-1988|Decreto 4.404/1988]]. O ano "98" da súmula é erro do original (ou do portal).')
s = nota(s, 'A descrição do imóvel 1-E (memorial descritivo) está no [[#art1_cpt|caput do art. 1º]], como no portal, em parágrafos sem marcador unidos ao caput.')
gravar(a, s)

# ---------------------------------------------------------------- 13979/2002: erros do original e anexo (mapa)
a = 'lei-estadual-13979-2002'
s = ler(a)
s = nota(s, 'Grafias do original mantidas: "dês lei" ([[#art3_cpt|art. 3º]], por "desta lei"), "passa e fazer parte" ([[#art2_cpt|art. 2º]]) e "revogadas as disposições com contrário" ([[#art4_cpt|art. 4º]]).')
s = nota(s, 'O [[#art2_cpt|art. 2º]] remete ao "mapa do anexo", que o portal não traz. O anexo não foi transcrito.')
gravar(a, s)

# ---------------------------------------------------------------- 12945/2000: altera a Lei 11.987/1998 (FEID)
a = 'lei-estadual-12945-2000'
s = ler(a)
s = fm_add(s, 'altera', 'lei-estadual-11987-1998')
s = nota(s, 'O [[#art11_cpt|art. 11]] dá nova redação ao § 1º do art. 1º e ao inciso IV do art. 3º da [[lei-estadual-11987-1998|Lei 11.987/1998]] (Fundo Estadual de Defesa dos Interesses Difusos – FEID), '
         'que não está na base. As redações novas ficaram no texto do art. 11, como no portal.')
s = nota(s, '[[#art2_par3_inc9|Art. 2º, § 3º, inciso IX]]: "controle da poluição veicular;sta em lei;", como no portal (trecho truncado na própria fonte; conferir no Diário Oficial).')
gravar(a, s)

# ---------------------------------------------------------------- 11067/1995: lista de espécies em tabela e itens do art. 3º
a = 'lei-estadual-11067-1995'
s = ler(a)
pag = open(os.path.join(sia.CACHE, 'portal-lei-estadual-11067-1995-alterado.html'), encoding='utf-8').read()
i, j = pag.find('A categoria supra'), pag.find('Ficam fazendo parte')
linhas_tab = []
for t in re.findall(r'(?is)<table.*?</table>', pag[i:j]):
    classe = ''
    for r in re.findall(r'(?is)<tr.*?</tr>', t):
        cel = [re.sub(r'\s+', ' ', _html.unescape(re.sub(r'<[^>]+>', '', c)).replace('\xa0', ' ')).strip()
               for c in re.findall(r'(?is)<td.*?</td>', r)]
        if len(cel) == 1:
            classe = cel[0]
        elif cel == ['NOME CIENTÍFICO', 'NOME VULGAR']:
            continue
        else:
            linhas_tab.append((classe, cel[0], cel[1]))
m = re.search(r'^\*\*Art\. 3º, caput\*\* \{#art3_cpt\} (.*)$', s, re.M)
cap = m.group(1)
k = cap.index('A categoria supra-citada é representada pelas seguintes espécies:') + len('A categoria supra-citada é representada pelas seguintes espécies:')
cauda = cap[cap.index('bem como as espécies:'):]
itens = re.findall(r'(\d)\s*°\.?\s*-\s*(.*?)(?=\s*\d\s*°\.?\s*-|$)', cauda[len('bem como as espécies:'):].strip())
assert len(itens) == 5, itens
novo = [f'**Art. 3º, caput** {{#art3_cpt}} {cap[:k]}', '',
        '**Art. 3º, Tabela 1 – Espécies da fauna ameaçada de extinção (sem título no original)** {#art3_tab1}', '']
novo += [f'- **Art. 3º, Tabela 1, linha {n}** {{#art3_tab1_lin{n}}} Classe: {c} | NOME CIENTÍFICO: {nc} | NOME VULGAR: {nv}'
         for n, (c, nc, nv) in enumerate(linhas_tab, 1)]
novo += [f'- **Art. 3º, Tabela 1, observação** {{#art3_tab1_obs}} bem como as espécies:', '']
novo += [f'- **Art. 3º, caput, item {n}** {{#art3_cpt_ite{n}}} {t.strip()}' for n, t in itens]
s = s[:m.start()] + '\n'.join(novo) + s[m.end():]
s = re.sub(r'^- 6 parágrafo\(s\) sem marcador.*\n', '', s, flags=re.M)
s = nota(s, f'[[#art3_tab1|Art. 3º, Tabela 1]]: a lista de espécies vem no portal em três quadros (MAMMALIA, RÉPTEIS e AVES), com as colunas "NOME CIENTÍFICO" e "NOME VULGAR" e sem título. '
         f'Virou uma tabela só ({len(linhas_tab)} linhas), com o título dado pelo conversor e a classe repetida em cada linha (campo "Classe"). '
         'O trecho "bem como as espécies:", que no original vem depois dos quadros e antes dos itens 1º a 5º, ficou na linha de observação da tabela; os itens viraram `art3_cpt_iteN`. '
         'Nomes científicos e autores como no portal (ex.: "Caiman latirostris (Daudin, 1802", sem o parêntese final).')
gravar(a, s)

# ---------------------------------------------------------------- 2791/1996: fórmulas e ordem do § 1º-A
a = 'decreto-estadual-2791-1996'
s = ler(a)
s = nota(s, 'Fórmulas dos §§ 3º a 5º do [[#art1|art. 1º]]: o portal as imprime em linha e sem a fração ("I1isup = A x x QA"); pelas definições que seguem, '
         'falta o termo Qcap/Q95%. O SIA, que traz a redação original, imprime a fração em três linhas ("Qcap" / "I1i sup = A x ----- x QA" / "Q10,7"). '
         'Transcritas como no portal; conferir no Diário Oficial (Decreto 1.590/2015).')
s = nota(s, 'O [[#art1_par1-a|§ 1º-A]], incluído pelo Decreto 1.590/2015, aparece no portal depois do § 7º; a posição foi mantida.')
s = nota(s, 'Revoga expressamente o [[decreto-estadual-974-1991|Decreto 974/1991]] ([[#art8_cpt|art. 8º]]).')
gravar(a, s)

# ---------------------------------------------------------------- 974/1991: alínea g (Decreto 2.124/1993) e revogação pelo 2.791/1996
a = 'decreto-estadual-974-1991'
s = ler(a)
s = troca(s, '  - **Art. 3º, § 1º, inciso II, alínea "f"** {#art3_par1_inc2_alif} Monumentos Naturais\n',
          '  - **Art. 3º, § 1º, inciso II, alínea "f"** {#art3_par1_inc2_alif} Monumentos Naturais\n'
          '  - **Art. 3º, § 1º, inciso II, alínea "g"** {#art3_par1_inc2_alig} #incluido Reservas Indígenas. *(Incluída pelo [[decreto-estadual-2124-1993#art1_cpt|Decreto 2124 de 25/02/1993]])*\n')
s = fm_add(s, 'alterado_por', 'decreto-estadual-2124-1993')
s = historico(s, ['| [[decreto-estadual-2124-1993|Decreto 2.124/1993]] | [[#art3_par1_inc2_alig|Art. 3º, § 1º, II, "g"]] | incluída |'])
s = revogar(s, 'decreto-estadual-2791-1996',
            'Revogado expressamente pelo [[decreto-estadual-2791-1996#art8_cpt|art. 8º do Decreto 2.791/1996]], que redefiniu os critérios técnicos de alocação do ICMS Ecológico '
            '(revogação vista na conversão do lote sia-005; o lote sia-004 tinha registrado este decreto como vigente). '
            'A alínea "g" do art. 3º, § 1º, II, foi incluída pelo [[decreto-estadual-2124-1993|Decreto 2.124/1993]], depois da [[lei-complementar-estadual-67-1993|Lei Complementar 67/1993]], que pôs as reservas indígenas entre as unidades de conservação da LC 59/1991.')
s = fm_set(s, 'texto', '"compilado até a revogação (alínea incluída pelo Decreto 2.124/1993)"') if re.search(r'^texto:', s, re.M) else \
    troca(s, '\nsituacao: revogada\n', '\nsituacao: revogada\ntexto: "compilado até a revogação (alínea incluída pelo Decreto 2.124/1993)"\n')
gravar(a, s)

# ---------------------------------------------------------------- LC 67/1993: link para a LC 59 e título da nova redação
a = 'lei-complementar-estadual-67-1993'
s = ler(a)
s = troca(s, 'O artigo 2º. da Lei Complementar nº. 59, de 1°. de outubro de 1991, passa',
          'O artigo 2º. da [[lei-complementar-estadual-59-1991|Lei Complementar nº. 59, de 1°. de outubro de 1991]], passa')
s = troca(s, '> **Nova redação, art. 2º** {#art1_cpt_alt1}', '> **Nova redação – Lei Complementar nº 59/1991, art. 2º** {#art1_cpt_alt1}')
s = fm_add(s, 'altera', 'lei-complementar-estadual-59-1991')
s = recita(s, a)
s = nota(s, 'Altera a [[lei-complementar-estadual-59-1991|Lei Complementar 59/1991]], revogada pela ' + L249 + ' (fora da base): esta Lei se exauriu com a revogação da lei que alterou.')
gravar(a, s)
NOVA_ART2 = re.search(r'^> "Art\. 2º\. (.*)"\.?$', s, re.M).group(1).rstrip('"')

# ---------------------------------------------------------------- LC 59/1991: compilada (LC 67/1993 e Lei 20.070/2019) e revogada
a = 'lei-complementar-estadual-59-1991'
s = ler(a)
m = re.search(r'^\*\*Art\. 2º, caput\*\* \{#art2_cpt\} (.*)$', s, re.M)
ART2_ORIG = m.group(1)
s = s[:m.start()] + ('**Art. 2º, caput** {#art2_cpt} #redacao-alterada ' + NOVA_ART2 +
                     ' *(Redação dada pela [[lei-complementar-estadual-67-1993#art1_cpt|Lei Complementar 67 de 08/01/1993]])*') + s[m.end():]
L20070 = open(N + 'lei-estadual-20070-2019.md', encoding='utf-8').read()
NOVA_ART6 = re.search(r'^> Art\. 6º (.*)$', L20070[L20070.index('{#art30_cpt_alt1}'):], re.M).group(1)
m = re.search(r'^\*\*Art\. 6º, caput\*\* \{#art6_cpt\} (.*)$', s, re.M)
s = s[:m.start()] + ('**Art. 6º, caput** {#art6_cpt} #redacao-alterada ' + NOVA_ART6 +
                     ' *(Redação dada pela [[lei-estadual-20070-2019#art30_cpt|Lei 20070 de 18/12/2019]])*') + s[m.end():]
s = fm_add(s, 'alterado_por', 'lei-complementar-estadual-67-1993')
s = fm_add(s, 'altera', 'lei-estadual-9491-1990')
s = historico(s, ['| [[lei-complementar-estadual-67-1993|Lei Complementar 67/1993]] | [[#art2_cpt|Art. 2º, caput]] | nova redação |',
                  '| [[lei-estadual-20070-2019|Lei 20.070/2019]] | [[#art6_cpt|Art. 6º, caput]] | nova redação |'])
s = troca(s, '\nsituacao: vigente\n', '\nsituacao: revogada\ntexto: "compilado até a revogação (redações da Lei Complementar 67/1993 e da Lei 20.070/2019); o SIA traz o texto original"\n')
s = fm_add(s, 'revogado_por', 'lei-complementar-estadual-249-2022')
s = nota(s, 'Revogada pela ' + L249 + ' (fora da base), segundo o portal Legislação Estadual do Paraná (codAto=8383), que mostra só a anotação de revogação, sem o texto. '
         'O texto é o do SIA (redigitação, não é a publicação oficial), compilado até a revogação. Mantida na base porque normas da base remetem a ela '
         '([[decreto-estadual-974-1991|Decreto 974/1991]], [[decreto-estadual-2791-1996|Decreto 2.791/1996]], [[decreto-estadual-2124-1993|Decreto 2.124/1993]], '
         '[[decreto-estadual-3446-1997|Decreto 3.446/1997]], [[portaria-iap-232-1998|Portaria IAP 232/1998]] e [[lei-estadual-20070-2019|Lei 20.070/2019]]).')
s = nota(s, f'[[#art2_cpt|Art. 2º, caput]], redação original (SIA), substituída pela da LC 67/1993: "{ART2_ORIG}" O parágrafo único do art. 2º é o original: a LC 67/1993 só deu nova redação ao caput.')
s = nota(s, '[[#art6_cpt|Art. 6º, caput]]: nova redação dada pelo [[lei-estadual-20070-2019#art30|art. 30 da Lei 20.070/2019]], que limita os efeitos aos cálculos das parcelas entregues em 2020 ([[lei-estadual-20070-2019#art31|art. 31]]).')
s = nota(s, 'O [[#art7_cpt|art. 7º]] altera o percentual do art. 1º, I, da [[lei-estadual-9491-1990|Lei 9.491/1990]] (de 80% para 75%); a alteração foi compilada lá.')
s = nota(s, 'Preâmbulo no SIA: "ESTADO DO PARA DECRETOU" (falta "NÁ"); mantido. As duas linhas iniciadas por hífen no [[#art4_cpt|art. 4º]] ("- cinqüenta por cento (50%) para municípios com mananciais..." e "...com unidades de conservação...") não têm marcador no SIA e ficaram no caput.')
s = troca(s, '> **Ementa:** Súmula: Dispõe', '> **Ementa:** Dispõe')
s = re.sub(r'^ementa: "Súmula: ', 'ementa: "', s, count=1, flags=re.M)
s = recita(s, a)
gravar(a, s)

# ---------------------------------------------------------------- Lei 9.491/1990: 80% → 75% (LC 59/1991) e revogada
a = 'lei-estadual-9491-1990'
s = ler(a)
s = troca(s, '{#art1_cpt_inc1} oitenta por cento (80%), considerado o valor adicionado nas operações relativas ao ICMS realizadas em cada município e em relação ao valor adicionado do Estado, apuradas segundo o disposto na [[lei-complementar-federal-63-1990|Lei Complementar Federal nº 63, de 11 de janeiro de 1990]].',
          '{#art1_cpt_inc1} #redacao-alterada setenta e cinco por cento (75%), considerado o valor adicionado nas operações relativas ao ICMS realizadas em cada município e em relação ao valor adicionado do Estado, apuradas segundo o disposto na [[lei-complementar-federal-63-1990|Lei Complementar Federal nº 63, de 11 de janeiro de 1990]]. *(Percentual alterado pela [[lei-complementar-estadual-59-1991#art7_cpt|Lei Complementar 59 de 01/10/1991]])*')
s = fm_add(s, 'alterado_por', 'lei-complementar-estadual-59-1991')
s = historico(s, ['| [[lei-complementar-estadual-59-1991|Lei Complementar 59/1991]] | [[#art1_cpt_inc1|Art. 1º, I]] | percentual de 80% para 75% |'])
s = troca(s, '\nsituacao: vigente\n', '\nsituacao: revogada\ntexto: "compilado até a revogação, só com a alteração da Lei Complementar 59/1991; o SIA traz o texto original"\n')
s = fm_add(s, 'revogado_por', 'lei-complementar-estadual-249-2022')
s = nota(s, 'Revogada pela ' + L249 + ' (fora da base), segundo o portal Legislação Estadual do Paraná (codAto=4924), que mostra só a anotação de revogação. '
         'O texto é o do SIA (redigitação). Mantida na base porque normas da base remetem a ela ([[decreto-estadual-974-1991|Decreto 974/1991]] e [[decreto-estadual-2791-1996|Decreto 2.791/1996]]).')
s = nota(s, '[[#art1_cpt_inc1|Art. 1º, I]]: o [[lei-complementar-estadual-59-1991#art7_cpt|art. 7º da LC 59/1991]] diz só "Fica alterado de oitenta por cento (80%) para setenta e cinco (75%) o artigo 1º, inciso 1"; '
         'o conversor trocou o percentual no texto do inciso, sem outra mudança. Outras alterações desta Lei até 2022 não foram verificadas.')
s = nota(s, 'Grafias do SIA mantidas: "Instituo Nacional de Colonização e Reforma Agrária 0 INCRA" (inciso IV, algarismo zero no lugar do hífen) e "entrará em vigor nada de sua publicação" ([[#art3_cpt|art. 3º]]).')
gravar(a, s)

# ---------------------------------------------------------------- Lei 13.039/2001: revogada
a = 'lei-estadual-13039-2001'
s = ler(a)
s = troca(s, '\nsituacao: vigente\n', '\nsituacao: revogada\n')
s = fm_add(s, 'revogado_por', 'lei-estadual-16322-2009')
s = nota(s, 'Revogada pela [[lei-estadual-16322-2009|Lei 16.322/2009]] (fora da base), segundo o portal Legislação Estadual do Paraná (codAto=5131), que mostra só a anotação "(Revogado pela Lei 16322 de 18/12/2009)". '
         'O texto é o do SIA (redigitação). Mantida na base porque a [[portaria-iap-26-2006|Portaria IAP 26/2006]] remete a ela.')
gravar(a, s)

# ---------------------------------------------------------------- tags revisadas
TAGS = {
    'lei-estadual-10671-1993': 'taxa-ambiental, isencao, imovel-rural',
    'lei-estadual-11054-1995': 'reserva-legal, app, manejo-florestal, reposicao-florestal, supressao-vegetacao, vegetacao-nativa, unidade-conservacao, mata-atlantica, fiscalizacao, incendio-florestal, lenha',
    'lei-estadual-11067-1995': 'fauna, especie-ameacada',
    'lei-estadual-12684-1999': 'unidade-conservacao',
    'lei-estadual-12945-2000': 'fundo-ambiental, multa, educacao-ambiental, unidade-conservacao',
    'lei-estadual-13039-2001': 'medicamento, residuo-servico-saude, logistica-reversa',
    'lei-estadual-13425-2002': 'laboratorio, orgao-gestor',
    'lei-estadual-13806-2002': 'qualidade-ar, emissao-atmosferica, padrao-emissao, fonte-fixa, fonte-movel, episodio-critico, automonitoramento, monitoramento, licenciamento-ambiental',
    'lei-estadual-13979-2002': 'unidade-conservacao, desapropriacao',
    'lei-estadual-14703-2005': 'regularizacao-fundiaria, imovel-rural',
    'lei-estadual-15431-2007': 'taxa-ambiental, isencao, imovel-rural, baixo-impacto-ambiental',
    'decreto-estadual-2124-1993': 'icms-ecologico, unidade-conservacao, terra-indigena',
    'decreto-estadual-2791-1996': 'icms-ecologico, manancial, unidade-conservacao, abastecimento',
    'lei-complementar-estadual-59-1991': 'icms-ecologico, manancial, unidade-conservacao',
    'lei-complementar-estadual-67-1993': 'icms-ecologico, unidade-conservacao, terra-indigena',
    'lei-estadual-9491-1990': 'icms-ecologico',
    'lei-estadual-9905-1992': 'apa, unidade-conservacao',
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
S_ = 'setorial em ambitos.json'
USO = {
    'lei-estadual-10671-1993': ('dispositivo', '', T_),
    'lei-estadual-11054-1995': ('ambos', '', T_),
    'lei-estadual-11067-1995': ('ambos', '', T_),
    'lei-estadual-12684-1999': ('norma', 'floresta estadual metropolitana | piraquara', N_),
    'lei-estadual-12945-2000': ('ambos', 'fundo estadual do meio ambiente | fema | biocredito', N_),
    'lei-estadual-13039-2001': ('norma', 'medicamentos vencidos | industria farmaceutica | distribuidora de medicamentos', S_),
    'lei-estadual-13425-2002': ('dispositivo', '', T_),
    'lei-estadual-13806-2002': ('ambos', '', T_),
    'lei-estadual-13979-2002': ('norma', 'parque estadual do boguacu | guaratuba', N_),
    'lei-estadual-14703-2005': ('norma', 'gleba 21 colonia paranavai | sao pedro do parana | porto sao jose', N_),
    'lei-estadual-15431-2007': ('dispositivo', '', T_),
    'decreto-estadual-2124-1993': ('norma', 'icms ecologico | reservas indigenas', S_),
    'decreto-estadual-2791-1996': ('ambos', 'icms ecologico | mananciais de abastecimento | unidades de conservacao', S_),
    'lei-complementar-estadual-59-1991': ('ambos', 'icms ecologico | mananciais de abastecimento | unidades de conservacao', S_),
    'lei-complementar-estadual-67-1993': ('norma', 'icms ecologico | reservas indigenas', S_),
    'lei-estadual-9491-1990': ('norma', 'icms | indices de participacao dos municipios', S_),
    'lei-estadual-9905-1992': ('norma', 'apa da serra da esperanca | serra geral', N_),
}
AMB = {
    'decreto-estadual-2124-1993': ['icms ecologico'],
    'decreto-estadual-2791-1996': ['icms ecologico', 'repasse de icms por mananciais', 'repasse de icms por unidades de conservacao'],
    'lei-complementar-estadual-59-1991': ['icms ecologico', 'repasse de icms por mananciais', 'repasse de icms por unidades de conservacao'],
    'lei-complementar-estadual-67-1993': ['icms ecologico'],
    'lei-estadual-9491-1990': ['icms ecologico', 'indice de participacao dos municipios no icms'],
    'lei-estadual-13039-2001': ['medicamentos vencidos', 'industria farmaceutica', 'distribuidora de medicamentos', 'farmacia'],
}
raw = open(B + 'uso-normas.csv', encoding='utf-8-sig').read()
# o Decreto 974/1991 passou a revogado
raw2 = re.sub(r'^(decreto-estadual-974-1991;[^;]*;[^;]*;[^;]*;)vigente;', r'\1revogada;', raw, count=1, flags=re.M)
if raw2 != raw:
    with open(B + 'uso-normas.csv', 'w', encoding='utf-8-sig', newline='') as f:
        f.write(raw2)
    raw = raw2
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
