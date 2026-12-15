"""Decreto Estadual 857/1979 (PDF da reprodução hospedada pelo DER/PR) -> normas/decreto-estadual-857-1979.md.

Fluxo: pdftotext + estruturar.py (skill norma-para-markdown) geram `entrada_decreto_857_1979.md`; este script
monta o arquivo da base (rótulos, IDs LexML, links, notas de alteração) e depois roda `consultas()`.
Uso: python scripts/conversor_sia/pos/pdf_857.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

AQUI = os.path.dirname(os.path.abspath(__file__))
ENT = open(os.path.join(AQUI, 'entrada_decreto_857_1979.md'), encoding='utf-8').read().split('\n')
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}


def rom(s):
    t = 0
    for i, c in enumerate(s):
        v = ROM[c]
        t += -v if i + 1 < len(s) and ROM[s[i + 1]] > v else v
    return t


L71 = '[[lei-estadual-7109-1979|Lei nº 7.109, de 17 de janeiro de 1979]]'


def links(t):
    t = t.replace('Lei nº 7.109, de 17 de janeiro de 1979', L71)
    t = t.replace('Lei Estadual nº 7.109, de 17 de janeiro de 1979', '[[lei-estadual-7109-1979|Lei Estadual nº 7.109, de 17 de janeiro de 1979]]')
    t = t.replace('Art. 4º da Lei Estadual nº 7.109/79', '[[lei-estadual-7109-1979#art4|Art. 4º da Lei Estadual nº 7.109/79]]')
    t = t.replace('Lei Estadual nº 7.109/79', '[[lei-estadual-7109-1979|Lei Estadual nº 7.109/79]]') if '[[lei-estadual-7109-1979#art4' not in t else t
    t = t.replace('Decreto nº 24.643, de 10 de julho de 1934 (Código de Águas)', '[[decreto-federal-24643-1934|Decreto nº 24.643, de 10 de julho de 1934]] (Código de Águas)')
    return t


def limpa_texto(t):
    t = t.strip()
    t = re.sub(r'^[–-]\s+', '', t)
    return t


corpo = []
art = None          # número do artigo atual (str)
pai = None          # 'cpt' | 'par1u' | 'parN' do dispositivo que recebe incisos
inc = None          # id do inciso atual (para alíneas)
secao_alt = None    # nota de alteração do capítulo atual
no_regulamento = False
ult_inc_xx = {}
alterado = {'decreto-estadual-2491-1988': 'Decreto nº 2.491/1988', 'decreto-estadual-2630-1988': 'Decreto nº 2.630/1988', 'decreto-estadual-4141-1988': 'Decreto nº 4.141/1988'}
ref = lambda slug, txt: f'[[{slug}|{txt}]]'
cap_alt = False


def pref():
    return 'anexo1_' if no_regulamento else ''


def rot():
    return 'Anexo, ' if no_regulamento else ''


for ln in ENT:
    if not ln.strip() or ln.startswith('# ') or ln.startswith('> '):
        continue
    if ln.startswith('O GOVERNADOR'):
        corpo += [f'**Preâmbulo** {{#preambulo}} {links(ln.strip())}', '']
        continue
    if ln.startswith('## REGULAMENTO'):
        no_regulamento = True
        corpo += ['---', '', '## ANEXO – REGULAMENTO A QUE SE REFERE O DECRETO Nº 857, DE 18 DE JULHO DE 1979 {#anexo1}', '']
        continue
    m = re.match(r'^(#{2,4}) (TÍTULO|CAPÍTULO|SEÇÃO) ([IVX]+) – (.*)$', ln)
    if m:
        nome = m.group(4)
        nota_cap = re.search(r'\s*\.\s*Reda[çc][ãa]o (?:deste|dada)[^.]*(?:\.[^.]*)?\.?$', nome)
        if m.group(2) != 'SEÇÃO':
            cap_alt = None
        if nota_cap:
            txt = nota_cap.group(0)
            nome = nome[:nota_cap.start()].strip()
            slug = 'decreto-estadual-2491-1988'
            cap_alt = slug
        nivel = {'TÍTULO': '###', 'CAPÍTULO': '####', 'SEÇÃO': '#####'}[m.group(2)]
        corpo += [f'{nivel} {m.group(2)} {m.group(3)} – {nome}', '']
        if cap_alt:
            corpo += [f'Alterações: redação deste capítulo dada pelo {ref("decreto-estadual-2491-1988", "Decreto nº 2.491, de 26 de fevereiro de 1988")}.', '']
        continue
    m = re.match(r'^- \*\*(.+?)\*\* ?(.*)$', ln)
    assert m, ln
    lab, txt = m.group(1), m.group(2)
    # "Art. 5º - A" / "§ 1º - A" / "Art. 8º - A": a letra maiúscula é a primeira palavra do texto
    mm = re.match(r'^(Art\. \d+º?|§ \d+º) - ([A-Z])$', lab)
    if mm:
        lab, txt = mm.group(1), mm.group(2) + ' ' + txt
    txt = limpa_texto(links(txt))
    if lab.startswith('Art.'):
        art = re.match(r'Art\. (\d+)', lab).group(1)
        corpo += [f'###### {rot()}Art. {art}{"º" if int(art) < 10 else ""} {{#{pref()}art{art}}}', '']
        anot = ''
        tag = ''
        if no_regulamento and cap_alt:
            tag = '#redacao-alterada '
            anot = f' *(Redação dada pelo {ref("decreto-estadual-2491-1988", "Decreto nº 2.491/1988")})*'
        if art == '17':
            anot = f' *(Redação dada pelo {ref("decreto-estadual-2630-1988", "Decreto nº 2.630, de 25 de março de 1988")})*'
            tag = '#redacao-alterada '
        corpo += [f'**{rot()}Art. {art}{"º" if int(art) < 10 else ""}, caput** {{#{pref()}art{art}_cpt}} {tag}{txt}{anot}']
        pai = 'cpt'
        inc = None
        corpo += ['']
        continue
    if lab.startswith('Parágrafo'):
        corpo.pop() if corpo and corpo[-1] == '' else None
        corpo += ['', f'**{rot()}Art. {art}{"º" if int(art) < 10 else ""}, parágrafo único** {{#{pref()}art{art}_par1u}} {txt}', '']
        pai, inc = 'par1u', None
        continue
    if lab.startswith('§'):
        n = re.match(r'§ (\d+)', lab).group(1)
        corpo.pop() if corpo and corpo[-1] == '' else None
        corpo += ['', f'**{rot()}Art. {art}{"º" if int(art) < 10 else ""}, § {n}º** {{#{pref()}art{art}_par{n}}} {txt}', '']
        pai, inc = f'par{n}', None
        continue
    ra = lambda: f'{rot()}Art. {art}{"º" if int(art) < 10 else ""}'
    paitxt = {'cpt': 'caput', 'par1u': 'parágrafo único'}.get(pai, f'§ {pai[3:]}º' if pai and pai.startswith('par') else '')
    if re.fullmatch(r'[IVXLC]+', lab):
        n = rom(lab)
        inc = f'{pref()}art{art}_{pai}_inc{n}'
        corpo.pop() if corpo and corpo[-1] == '' else None
        extra = ''
        tag = ''
        m2 = re.search(r'\s*\.\s*Incisos XIX e X.*$', txt)
        if m2:
            txt = txt[:m2.start()].strip()
        if art == '6' and n in (19, 20):
            tag = '#incluido '
            extra = f' *(Incluído pelo {ref("decreto-estadual-4141-1988", "Decreto nº 4.141/1988")})*'
        corpo += [f'- **{ra()}, {paitxt}, inciso {lab}** {{#{inc}}} {tag}{txt}{extra}']
        continue
    ma = re.fullmatch(r'([a-z])\)', lab)
    if ma:
        letra = ma.group(1)
        corpo.pop() if corpo and corpo[-1] == '' else None
        if inc and not pai.startswith('par'):
            pass
        base_id = inc if (inc and pai == 'cpt' and art not in ('8', '11')) else f'{pref()}art{art}_{pai}'
        if art == '11' and pai.startswith('par'):
            base_id = f'{pref()}art{art}_{pai}'
        if art == '8':
            base_id = f'{pref()}art{art}_cpt'
        alvo_txt = ''
        corpo += [f'- **{ra()}, {("caput" if base_id.endswith("_cpt") else paitxt)}, alínea "{letra}"** {{#{base_id}_ali{letra}}} {txt}']
        continue
    raise SystemExit(f'rótulo não tratado: {lab}')


FM = """---
norma: Decreto Estadual nº 857/1979
arquivo: decreto-estadual-857-1979
tipo: decreto
esfera: estadual
uf: PR
numero: 857
ano: 1979
data_assinatura: 1979-07-18
orgao: Governo do Estado do Paraná
ementa: "Regulamenta a Lei nº 7.109, de 17 de janeiro de 1979, que institui o Sistema de Proteção do Meio Ambiente."
situacao: vigente
regulamenta: ["[[lei-estadual-7109-1979]]"]
altera: []
alterado_por: ["[[decreto-estadual-2491-1988]]", "[[decreto-estadual-2630-1988]]", "[[decreto-estadual-4141-1988]]"]
revoga: []
revogado_por: []
cita: []
tags: [poluicao, licenciamento-ambiental, multa, fiscalizacao, auto-infracao, interdicao, processo-administrativo, infracao-ambiental, sancao, recursos-hidricos]
fonte: "Reprodução em PDF do Decreto 857/1979 com o Regulamento (7 páginas, texto digital) hospedada no site do DER/PR (arquivo decreto857_1979.pdf, metadados de autoria de consultoria ambiental), não é a publicação oficial; o texto traz as alterações dos Decretos 2.491/1988, 2.630/1988 e 4.141/1988 (notas do próprio PDF)"
---

# Decreto Estadual nº 857, de 18 de julho de 1979 {#decreto-estadual-857-1979}

> **Ementa:** Regulamenta a Lei nº 7.109, de 17 de janeiro de 1979, que institui o Sistema de Proteção do Meio Ambiente.

"""
REL = """
---

## Relação com outras normas {#relacao-outras-normas}

Regulamenta a [[lei-estadual-7109-1979|Lei Estadual nº 7.109/1979]] (Sistema de Proteção do Meio Ambiente).

## Histórico de alterações {#historico-alteracoes}

| Norma | Dispositivo | Alteração |
|---|---|---|
| [[decreto-estadual-4141-1988|Decreto nº 4.141/1988]] | [[#anexo1_art6_par1u_inc19|Regulamento, art. 6º, parágrafo único, incisos XIX e XX]] | Incluídos |
| [[decreto-estadual-2491-1988|Decreto nº 2.491, de 26 de fevereiro de 1988]] | [[#anexo1_art10|Regulamento, Título III, Capítulo II (arts. 10 a 12)]] | Nova redação do capítulo |
| [[decreto-estadual-2491-1988|Decreto nº 2.491, de 26 de fevereiro de 1988]] | [[#anexo1_art13|Regulamento, Título III, Capítulo III (arts. 13 a 17)]] | Nova redação do capítulo |
| [[decreto-estadual-2630-1988|Decreto nº 2.630, de 25 de março de 1988]] | [[#anexo1_art17_cpt|Regulamento, art. 17, caput]] | Nova redação |

## Notas de transcrição {#notas-transcricao}

Fonte: reprodução em PDF hospedada pelo DER/PR (https://www.der.pr.gov.br/sites/der/arquivos_restritos/files/documento/2019-12/decreto857_1979.pdf), 7 páginas com texto digital, extraído com `pdftotext` e estruturado com o `estruturar.py` da skill `norma-para-markdown`. Não é a publicação oficial; a data de publicação e a página do Diário Oficial não constam do arquivo.

- O PDF traz o texto compilado (o decreto e o Regulamento anexo, com as notas de alteração em rodapé de cada trecho). As redações anteriores dos capítulos reescritos não aparecem no PDF e não foram transcritas (regra da base).
- O arquivo não traz fecho, local e data de assinatura nem assinaturas; a data de assinatura (18/07/1979) vem do título do próprio decreto.
- O Regulamento não tem numeração própria de anexo; recebeu o ID `anexo1`, e os dispositivos dele levam o prefixo `anexo1_` e o rótulo "Anexo, Art. N", como no Decreto 1.502/1992.
- Os Decretos 2.491/1988, 2.630/1988 e 4.141/1988 não estão na base; os links são pendentes. A nota do PDF sobre o Decreto 2.491 diz "Redação deste Capítulo dada pelo Decreto nº 2.491/88" para o Capítulo II e, para o Capítulo III, "Decreto nº 2.491, de 26 de fevereiro de 1988"; a tag `#redacao-alterada` e a nota ficaram no caput de cada artigo dos capítulos. A nota do art. 17 ("Redação dada pelo Decreto nº 2.630, de 25/03/88") está depois do caput e foi aplicada só a ele.
- Erros do original mantidos: o art. 6º, parágrafo único, inciso XX, cita o "Decreto nº 24.463, de 10 de julho de 1934 (Código de Águas)"; o número correto do Código de Águas é 24.643 (o inciso XIX o cita corretamente). O art. 11, § 1º, alínea "c", diz "perigo eminente" (por "iminente"); "aqüíferos", "conseqüências" e "cinqüenta" estão na grafia da época. O inciso XX do art. 6º termina com a nota "Incisos XIX e XX acrescidos pelo Decreto nº 4.141/88", que virou anotação de inclusão nos dois incisos.
- A numeração dos incisos do art. 4º segue o original (I a X), com ponto final no inciso IX e no X no lugar de ponto e vírgula.
- Vigência a conferir: o Regulamento tem muitas matérias (licenciamento, multas, processo administrativo) tratadas depois por normas mais novas, como a Lei 10.066/1992, o Decreto 1.502/1992 e a Lei 12.945/2000. Não há anotação de revogação do decreto no material consultado, mas a revogação tácita é possível em parte. As referências a SUREHMA e à Secretaria de Estado do Interior são históricas (a SUREHMA foi sucedida pelo IAP, hoje IAT).
- Marcadores `-` e `–` depois dos rótulos dos dispositivos ("Art. 1º -") não fazem parte do texto e foram retirados; o texto dos dispositivos é o publicado.
"""
saida = FM + '\n'.join(corpo) + '\n' + REL
gravar('decreto-estadual-857-1979', recita(saida, 'decreto-estadual-857-1979'))
print('ok')
tags({'decreto-estadual-857-1979': 'poluicao, licenciamento-ambiental, multa, fiscalizacao, auto-infracao, interdicao, processo-administrativo, infracao-ambiental, sancao, recursos-hidricos'})
consultas({'decreto-estadual-857-1979': ('norma', 'regulamento da lei de protecao do meio ambiente | multa por poluicao | sistema de protecao do meio ambiente', S_)},
          {'decreto-estadual-857-1979': ['regulamento da lei 7109 de 1979']})
