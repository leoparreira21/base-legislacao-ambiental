# Edições manuais do lote pr-004 (resoluções conjuntas e portarias da fonte legislacao-pr).
# Uso: python scripts/conversor_sia/portal.py <lote> --forcar && python scripts/conversor_sia/pos/sia_009.py
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

# ---------------------------------------------------------------- Portaria AGUASPARANÁ 46/2015
a = 'portaria-aguasparana-46-2015'
s = ler(a)
m = re.search(r'(\*\*Preâmbulo\*\* \{#preambulo\} .*?resolve:) 1º (.*?) § Único (.*?) 2º (.*?) (Curitiba, 16 de outubro de 2015\.) (Amin José.*)\n', s, re.S)
assert m
pre, c1, pu, c2, fecho, ass = m.groups()
corpo = (f'{pre}\n\n###### Art. 1º {{#art1}}\n\n**Art. 1º, caput** {{#art1_cpt}} {c1}\n\n'
         f'**Art. 1º, parágrafo único** {{#art1_par1u}} {pu}\n\n'
         f'###### Art. 2º {{#art2}}\n\n**Art. 2º, caput** {{#art2_cpt}} {c2}\n\n---\n\n'
         f'**Fecho** {{#fecho}} {fecho}\n\n**Assinaturas** {{#assinaturas}} {ass}\n')
s = s[:m.start()] + corpo + s[m.end():]
s = re.sub(r'\n---\n\n---\n\n## Relação', '\n## Relação', s, count=1)
s = sem_nota_parser(s)
s = re.sub(r'^- O ato não tem artigos.*\n', '', s, flags=re.M)
s = nota(s, 'O original numera os dispositivos como "1º" e "2º", sem a palavra "Art.", e grafa "§ Único"; os rótulos seguem o padrão da base (Art. 1º, parágrafo único; Art. 2º).')
s = nota(s, 'Cláusula de revogação genérica ("revogadas as disposições em contrário"): nenhuma revogação concreta identificada. A Portaria nº 46/2010 do Instituto das Águas, que aprovou o Manual Técnico de Outorga, não está na base.')
s = recita(s, a)
gravar(a, s)

# ---------------------------------------------------------------- Portaria DER 62/2016
a = 'portaria-der-62-2016'
s = ler(a)
m = re.search(r'\*\*Disposição 1 \(sem numeração no original\)\*\* \{#disposicao1\} RESOLVE (.*?)\n\n---\n', s, re.S)
t = m.group(1).replace('________________________________ 1 ', '')
cabeca, resto = t.split(' 1. OBJETIVO ', 1)
secs = {}
partes = re.split(r' (?=[2-6]\. [A-ZÂÇÃ]{4})', '1. OBJETIVO ' + resto)
out = ['**Disposição 1 (sem numeração no original)** {#disposicao1} RESOLVE ' + cabeca.strip()]
out.append('')


def alineas(txt, base, rotulo):
    """Separa a), b), ... em sequência (não confunde com i), ii) romanos dentro das alíneas)."""
    pos = []
    i = 0
    for letra in 'abcdefghi':
        k = txt.find(f' {letra}) ', i) if pos else txt.find(f'{letra}) ')
        if k < 0:
            break
        pos.append((letra, k))
        i = k + 3
    if not pos:
        return txt, []
    intro = txt[:pos[0][1]].strip()
    itens = []
    for n, (letra, k) in enumerate(pos):
        fim = pos[n + 1][1] if n + 1 < len(pos) else len(txt)
        itens.append((letra, txt[k + 3:fim].strip()))
    return intro, itens


TIT = {'1': 'OBJETIVO', '2': 'ÂMBITO DE APLICAÇÃO', '3': 'EMBASAMENTO LEGAL', '4': 'PROCEDIMENTOS', '5': 'DOAÇÃO',
       '6': 'VALORES LIMITES DE AUTORIZAÇÃO DE PROCESSOS'}
for p in partes:
    num = p[0]
    titulo = TIT[num]
    corpo = p[len(f'{num}. {titulo}'):].strip()
    out.append(f'## {num}. {titulo} {{#ite{num}}}')
    out.append('')
    subs = re.split(r' (?=%s\.\d+ [–-] )' % num, corpo) if num in '45' or num == '6' else [corpo]
    if len(subs) == 1 and not re.match(r'%s\.\d+ ' % num, corpo):
        if corpo:
            out.append(f'**Item {num}** {{#ite{num}_txt}} {corpo}')
            out.append('')
        continue
    pre = subs[0] if not re.match(r'%s\.\d+ ' % num, subs[0]) else ''
    if pre:
        out.append(f'**Item {num}** {{#ite{num}_txt}} {pre}')
        out.append('')
    for sb in subs:
        mm = re.match(r'(%s\.\d+) [–-] (.*)' % num, sb, re.S)
        if not mm:
            continue
        sid, tx = mm.groups()
        idn = 'ite' + sid.replace('.', '-')
        intro, itens = alineas(tx, idn, f'Item {sid}')
        out.append(f'**Item {sid}** {{#{idn}}} {intro}')
        for letra, tx2 in itens:
            out.append(f'- **Item {sid}, alínea "{letra}"** {{#{idn}_ali{letra}}} {tx2}')
        out.append('')
s = s[:m.start()] + '\n'.join(out).rstrip() + '\n\n---\n' + s[m.end():]
s = sem_nota_parser(s)
s = re.sub(r'^- O ato não tem artigos.*\n', '', s, flags=re.M)
s = nota(s, 'O ato não tem artigos: o texto é o regulamento anexo ao "RESOLVE", com itens numerados de 1 a 6 (títulos em maiúsculas). Os itens seguem o padrão "Itens numerados" do README (`iteN-M`, alíneas `_aliX`). '
         'Os itens 4.1 a 4.3 e 5.3 a 5.5 estão como no portal; a numeração do item 5 pula de "5." para "5.3" no original (itens 5.1 e 5.2 não existem no texto publicado).')
s = nota(s, 'Havia uma chamada de nota de rodapé ("1") depois do item 4.3, sem o texto da nota no portal; a marca foi omitida.')
s = nota(s, 'Cita a "Portaria n.º 272/2006 – DG/DER/PR", que não está na base. O portal não anota alterações nem revogação desta Portaria.')
s = recita(s, a)
gravar(a, s)

# ---------------------------------------------------------------- Res. Conjunta SEMA/IAP 1/2010: revogada por inteiro
a = 'resolucao-conjunta-sema-iap-1-2010'
s = ler(a)
s = fm_set(s, 'situacao', 'revogada')
s = nota(s, 'Revogada por inteiro pela Resolução Conjunta SEDEST/IAT nº 26/2020, de 26/11/2020 (indicação do cadastro da fila e do portal; essa resolução não está na base e por isso `revogado_por` fica vazio). '
         'O texto é o da publicação original, mantido como histórico porque a [[portaria-iap-227-2018|Portaria IAP 227/2018]] a cita.')
s = nota(s, 'O [[#art7_cpt|art. 7º]] revoga as Resoluções Conjuntas SEMA/IAP nº 22/2007 e nº 1/2009, que não estão na base.')
gravar(a, s)

# ---------------------------------------------------------------- Res. Conjunta SEDEST/IAP 17/2019: parágrafo único do art. 3º
a = 'resolucao-conjunta-sedest-iap-17-2019'
s = ler(a)
m = re.search(r'(- \*\*Art\. 3º, caput, alínea "b"\*\* \{#art3_cpt_alib\} .*?)\s+único (Para a implantação.*?)\n', s)
assert m
s = s[:m.start()] + m.group(1) + f'\n\n**Art. 3º, parágrafo único** {{#art3_par1u}} {m.group(2)}\n' + s[m.end():]
s = sem_nota_parser(s)
s = re.sub(r'^- 1 parágrafo\(s\) sem marcador.*\n', '', s, flags=re.M)
s = nota(s, '[[#art3|Art. 3º]]: o parágrafo único vem grafado "único" na mesma linha da alínea "b" no portal; separado como parágrafo único.')
gravar(a, s)

# ---------------------------------------------------------------- Res. Conjunta SEDEST/IAP 10/2019
a = 'resolucao-conjunta-sedest-iap-10-2019'
s = ler(a)
# art. 4º, § 1º: incisos I e II e alíneas do inciso II
m = re.search(r'\*\*Art\. 4º, § 1º\*\* \{#art4_par1\} (O cadastro dos imóveis poderá ocorrer nas seguintes categorias:) I (ARAS - .*?) II (ASAS - .*?)\n- \*\*Art\. 4º, § 1º, alínea "a"\*\* \{#art4_par1_alia\} (.*?)\n- \*\*Art\. 4º, § 1º, alínea "b"\*\* \{#art4_par1_alib\} (.*?)\n', s, re.S)
assert m
c, i1, i2, la, lb = m.groups()
novo = (f'**Art. 4º, § 1º** {{#art4_par1}} {c}\n'
        f'- **Art. 4º, § 1º, inciso I** {{#art4_par1_inc1}} {i1}\n'
        f'- **Art. 4º, § 1º, inciso II** {{#art4_par1_inc2}} {i2}\n'
        f'  - **Art. 4º, § 1º, inciso II, alínea "a"** {{#art4_par1_inc2_alia}} {la}\n'
        f'  - **Art. 4º, § 1º, inciso II, alínea "b"** {{#art4_par1_inc2_alib}} {lb}\n')
s = s[:m.start()] + novo + s[m.end():]
# art. 7º: parágrafo único com incisos
m = re.search(r'\*\*Art\. 7º, caput\*\* \{#art7_cpt\} (O Instituto.*?ASAS\.) único (Dentre os critérios.*?devem constar:)\n', s)
assert m
s = s[:m.start()] + f'**Art. 7º, caput** {{#art7_cpt}} {m.group(1)}\n\n**Art. 7º, parágrafo único** {{#art7_par1u}} {m.group(2)}\n' + s[m.end():]
s = s.replace('- **Art. 7º, caput, inciso', '- **Art. 7º, parágrafo único, inciso')
s = re.sub(r'\{#art7_cpt_inc(\d+)\}', r'{#art7_par1u_inc\1}', s)
# art. 9º: parágrafo único e intertítulo IV
m = re.search(r'\*\*Art\. 9º, caput\*\* \{#art9_cpt\} (Os animais.*?IAP\.) único (A destinação.*?SISFAUNA\.) IV (DA DESATIVAÇÃO/ DESCADASTRAMENTO DAS ÁREAS)\n', s)
assert m
for n in (7, 6, 5, 4):
    s = s.replace(f'{{#sub{n}}}', f'{{#sub{n + 1}}}')
s = s[:m.start()] + (f'**Art. 9º, caput** {{#art9_cpt}} {m.group(1)}\n\n**Art. 9º, parágrafo único** {{#art9_par1u}} {m.group(2)}\n\n'
                     f'### IV {m.group(3)} {{#sub4}}\n') + s[m.end():]
# art. 12: incisos I, II, IV e V
m = re.search(r'\*\*Art\. 12, caput\*\* \{#art12_cpt\} (Previamente.*?destinação:) I (O animal.*?subespécie;) II (A soltura somente.*?espécies;)\n- \*\*Art\. 12, caput, inciso III\*\* \{#art12_cpt_inc3\} (.*?;) IV (A soltura mediata.*?IAP;) V (A soltura de espécies exóticas.*?permitida;)\n', s, re.S)
assert m
c, i1, i2, i3, i4, i5 = m.groups()
rot = lambda n, r, t: f'- **Art. 12, caput, inciso {r}** {{#art12_cpt_inc{n}}} {t}\n'
s = s[:m.start()] + f'**Art. 12, caput** {{#art12_cpt}} {c}\n' + rot(1, 'I', i1) + rot(2, 'II', i2) + rot(3, 'III', i3) + rot(4, 'IV', i4) + rot(5, 'V', i5) + s[m.end():]
s = sem_nota_parser(s)
s = re.sub(r'^- 18 parágrafo\(s\) sem marcador.*\n', '', s, flags=re.M)
s = re.sub(r'^- Intertítulos sem número no original \(6\).*\n', '', s, flags=re.M)
s = nota(s, 'Intertítulos do original ("I DO CADASTRAMENTO...", "II CRITÉRIOS...", "III DA ORIGEM...", "IV DA DESATIVAÇÃO/ DESCADASTRAMENTO...", "V PROCEDIMENTOS...", "VI DAS RESPONSABILIDADES E BENEFÍCIOS...", "VII DAS RESPONSABILIDADES DO INSTITUTO AMBIENTAL DO PARANÁ") viraram cabeçalhos `sub1` a `sub7`.')
s = nota(s, 'O portal junta, no mesmo parágrafo, incisos e parágrafos únicos dos arts. 4º, 7º, 9º e 12; foram separados à mão. '
         'No art. 5º, as alíneas "h" (inciso I) e "g" (inciso II) trazem uma lista de aspectos da proposta técnica numa linha só, sem marcadores no portal; mantidas como estão.')
s = nota(s, 'O art. 3º, inciso III, do original descreve "áreas de reabilitação" com a mesma letra "ARAS" do art. 4º; mantido como publicado.')
gravar(a, s)

# ---------------------------------------------------------------- tags, consultas
tags({
    'resolucao-conjunta-sema-iap-1-2010': 'compensacao, unidade-conservacao, licenciamento-ambiental, impacto-ambiental',
    'resolucao-conjunta-sema-iap-3-2015': 'licenciamento-ambiental, supressao-vegetacao, parecer-tecnico, orgao-gestor',
    'resolucao-conjunta-sema-iap-7-2015': 'sicar, car, pra, reserva-legal, regularizacao',
    'resolucao-conjunta-sedest-iap-17-2019': 'fauna',
    'resolucao-conjunta-sedest-iap-10-2019': 'fauna, programa-ambiental, termo-compromisso, monitoramento',
    'portaria-der-62-2016': 'empreendimento-rodoviario, supressao-vegetacao, doacao',
    'portaria-aguasparana-46-2015': 'outorga, recursos-hidricos, dispensa',
})
consultas({
    'resolucao-conjunta-sema-iap-1-2010': ('norma', 'gradacao de impacto ambiental | compensacao ambiental unidade de conservacao', S_),
    'resolucao-conjunta-sema-iap-3-2015': ('norma', 'camara tecnica florestal', S_),
    'resolucao-conjunta-sema-iap-7-2015': ('norma', 'sicar parana | programa de regularizacao ambiental', S_),
    'resolucao-conjunta-sedest-iap-17-2019': ('norma', 'centro de apoio a fauna silvestre | cafs', S_),
    'resolucao-conjunta-sedest-iap-10-2019': ('norma', 'programa voo livre | area de soltura de animais silvestres | aras asas', S_),
    'portaria-der-62-2016': ('norma', 'corte de arvores na faixa de dominio | doacao de madeira', S_),
    'portaria-aguasparana-46-2015': ('norma', 'lancamento concentrado de aguas pluviais | dispensa de outorga', S_),
}, {
    'resolucao-conjunta-sema-iap-1-2010': ['compensacao ambiental de unidade de conservacao'],
    'resolucao-conjunta-sema-iap-3-2015': ['camara tecnica florestal'],
    'resolucao-conjunta-sema-iap-7-2015': ['sicar', 'programa de regularizacao ambiental'],
    'resolucao-conjunta-sedest-iap-17-2019': ['centro de apoio a fauna silvestre'],
    'resolucao-conjunta-sedest-iap-10-2019': ['soltura de fauna silvestre', 'programa voo livre'],
    'portaria-der-62-2016': ['corte de arvores na faixa de dominio'],
    'portaria-aguasparana-46-2015': ['dispensa de outorga', 'aguas pluviais'],
})
