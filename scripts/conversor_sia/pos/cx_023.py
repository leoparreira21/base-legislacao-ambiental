"""Revisão reaplicável das portarias IAP do cx-023."""
from cx_003 import bloco, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_019 import historico
from cx_021 import linhas_fonte
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
64-2007;defeso pesca;defeso | migracao de peixes | itaipu
64-2015;fiscalizacao termo-compromisso;publicidade de termos de compromisso
64-2016;unidade-conservacao;bebida alcoolica | visitacao
65-2011;licenciamento-ambiental posto-combustivel;revenda de combustiveis | cadastro | readequacao
66-2015;licenciamento-ambiental;dispensa de licenca | sacaria zanetti
67-1994;icms-ecologico unidade-conservacao;icms ecologico | restricao territorial
67-2003;licenciamento-ambiental;centrais hidreletricas | suspensao de licencas
67-2005;;lotacao de advogados
67-2014;reservatorio zoneamento;uhe capivara | sertaneja | rancho alegre | leopolis
68-2011;lenha;material lenhoso | enxurradas | litoral
69-2015;app licenciamento-ambiental reservatorio;metodologia dias | app de reservatorio | fmap
70-2016;agrotoxico taxa-ambiental;cadastro ambiental de agrotoxicos | taxa ambiental
71-2010;plano-manejo unidade-conservacao zona-amortecimento;parque florestal de ibipora | zona de amortecimento
72-2003;licenciamento-ambiental reservatorio;condominio | loteamento | entorno de reservatorio
74-2004;pesca;acidente ferroviario | rio nhundiaquara | morretes
75-2001;pesca;oleoduto olapa | derramamento de oleo | morretes
75-2005;fiscalizacao lenha;doacao de lenha | material apreendido
75-2019;;licenca especial de servidores
78-2004;autorizacao-florestal;autorizacao florestal | pato branco
78-2013;produto-florestal-nao-madeireiro;pinhao | araucaria
"""
EMENTAS = {
    '64-2015': 'Disciplina a publicação dos termos de compromisso firmados e cumpridos com o IAP e revoga a Portaria IAP nº 61/2015.',
    '64-2016': 'Disciplina o consumo de bebidas alcoólicas, os horários e o comércio de alimentos em unidades de conservação.',
    '65-2011': 'Estabelece prazos para o cadastro e a apresentação de proposta de readequação dos revendedores de combustíveis.',
    '66-2015': 'Suspende a Dispensa de Licenciamento Ambiental Estadual nº 002719.',
    '67-2003': 'Suspende o licenciamento e as licenças de centrais hidrelétricas, com ressalva para renovação de licenças de operação, e revoga as Portarias 28/2003 e 52/2003.',
    '67-2014': 'Altera zonas do entorno do reservatório de Capivara em Sertaneja, Rancho Alegre e Leópolis.',
    '69-2015': 'Adota a metodologia de Dias para a delimitação de APP de reservatórios de geração hidrelétrica no licenciamento ambiental.',
    '70-2016': 'Fixa taxas de alteração ou atualização do Cadastro Ambiental de Agrotóxicos e outros Biocidas.',
    '71-2010': 'Aprova o perímetro da zona de amortecimento do Parque Florestal de Ibiporã.',
    '75-2001': 'Restringe a pesca, as queimadas, o lazer aquático e a captação de água na área atingida pelo derramamento de óleo em Morretes.',
    '75-2019': 'Concede licença especial a servidores do Instituto Ambiental do Paraná.',
}
PUBLICACOES = {
    '64-2015': ('2015-04-27', '9439', 62),
    '64-2016': ('2016-04-22', '9682', 50),
    '65-2011': ('2011-04-20', '8450', 74),
    '66-2015': ('2015-04-30', '9442', 434),
    '67-2014': ('2014-04-04', '9180', 121),
    '68-2011': ('2011-04-11', '8443', 49),
    '71-2010': ('2010-05-14', '8221', 39),
    '78-2013': ('2013-03-19', '8920', 37),
}
ZONAS = (
    ('Sertaneja', 'Z2', 2),
    ('Rancho Alegre', 'Z4', 3),
    ('Leópolis', 'Z2', 4),
)


def publicacao(s, chave):
    data, edicao, pagina = PUBLICACOES[chave]
    linha = re.search(r'^data_assinatura: .*$', s, re.M)[0]
    s = re.sub(r'^data_publicacao: .*\n', '', s, flags=re.M)
    s = trocar(s, linha, linha + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"')
    return re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)


def revisar(chave, s, item):
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in PUBLICACOES:
        s = publicacao(s, chave)
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave == '64-2007':
        s = s.replace('[[decreto-estadual-3179-1999|', '[[decreto-federal-3179-1999|')
        s = nota(s, 'A data atribuída à Lei nº 96058 no art. 4º coincide com a Lei Federal nº 9.605, de 12/02/1998. Conferir o número e o ano no original. O defeso começa em 05/04/2007 no art. 1º, antes da assinatura.')
    elif chave == '64-2015':
        s = nota(s, 'O art. 2º revoga a regra de publicidade do item 2.2.6 do Manual de Fiscalização. A Portaria 246/2011 aprova a versão de 2011, cujo anexo está ausente na base. Conferir a versão e o dispositivo do manual.')
    elif chave == '64-2016':
        s = nota(s, 'Conferir a revogação tácita da Portaria IAP 34/2016. Os arts. 1º e 2º voltam a disciplinar o consumo de bebidas alcoólicas e o horário em unidades de conservação.')
    elif chave == '67-1994':
        linhas = linhas_fonte(item)
        i, j = linhas.index('ANEXO I'), linhas.index('ANEXO II')
        s = separar_assinatura(s, 'ANEXO I',
                               bloco(1, 'ANEXO I — Conceitos e fórmulas', linhas[i+1:j]) +
                               bloco(2, 'ANEXO II — Categorias de manejo e fatores de conservação', linhas[j+1:]))
        s = nota(s, 'A ficha lineariza o quadro do Anexo I, mistura duas colunas da legenda e repete AUCE em dois grupos de fórmulas. Conferir o quadro publicado antes de aplicar os coeficientes.')
    elif chave == '67-2003':
        for alvo in ('28-2003', '52-2003'):
            n = alvo.zfill(7)
            padrao = r'(?m)(^\*\*Disposição 3 .*?)\b0?' + re.escape(n.replace('-', '/')) + r'\b'
            s = re.sub(padrao, rf'\1[[{BASE + alvo}|0{n.replace("-", "/")}]]', s)
    elif chave == '67-2005':
        linhas = linhas_fonte(item)
        inicio = linhas.index('Nome RG Lotação Local de Exercício')
        quadro = '\n'.join(
            f'- **Art. 1º, caput, linha {i}** {{#art1_cpt_mrc{i}}} {l}'
            for i, l in enumerate(linhas[inicio:inicio+4], 1))
        s = re.sub(r'(?m)(^\*\*Art\. 1º, caput\*\* .*?:) Nome RG Lotação Local de Exercício.*$',
                   lambda m: m[1] + '\n' + quadro, s)
        s = re.sub(r'^- 4 parágrafo.*\n', '', s, flags=re.M)
    elif chave == '67-2014':
        s = trocar(s, 'IAP n°s 005/2002 e 215/2011',
                   'IAP n°s [[portaria-iap-5-2002|005/2002]] e [[portaria-iap-215-2011|215/2011]]')
        s = nota(s, 'O texto e a edição nº 9180 descrevem as transições de zona sem fornecer perímetros ou mapa substituto. A letra Z aparece com traço na publicação.')
    elif chave == '68-2011':
        for i in range(1, 6):
            s = re.sub(rf'(?m)^((?:###### |\*\*)Art\. ){i}0\b', rf'\g<1>{i}º', s)
            s = s.replace(f'{{#art{i}0}}', f'{{#art{i}}}').replace(f'{{#art{i}0_cpt}}', f'{{#art{i}_cpt}}')
        s = nota(s, 'A sequência 10, 20, 30, 40 e 50 corresponde aos artigos com ordinal na página 49 da edição nº 8443. O texto da ficha conserva zeros em lugar dos ordinais.')
    elif chave == '69-2015':
        linhas = linhas_fonte(item)
        i = next(i for i, l in enumerate(linhas) if l.startswith('Anexo da Portaria IAP'))
        anexos = (bloco(1, 'ANEXO — Procedimento para delimitação de APP de reservatórios', linhas[i+1:-1]) +
                  pendente(2, 'Diagrama explicativo da delimitação de APP de reservatório artificial de PCHs'))
        s = separar_final(s, 6, linhas[i-2:i], anexos)
        s = re.sub(r'^- (?:O texto cita anexo\(s\)|Conferência automática do parser:).*\n', '', s, flags=re.M)
        s = nota(s, 'O art. 3º copiado no anexo pertence à Resolução CONAMA 302/2002. A expressão matemática da etapa 5 e a figura são anunciadas na ficha, mas não foram reproduzidas.')
    elif chave == '71-2010':
        s = acrescentar_anexos(s, pendente(1, 'Mapa e memorial descritivo da zona de amortecimento'))
        s = nota(s, 'O mapa e o memorial descritivo não constam do texto da ficha.')
    elif chave == '72-2003':
        s = historico(s, BASE + '154-2003', 'Dispositivos não especificados',
                      'Derrogação genérica. Alcance pendente de conferência')
        s = s.replace('[[portaria-iap-154-2003#art1]]', '[[portaria-iap-154-2003#art9]]')
        s = re.sub(r'^texto: compilado[^\n]*\n', '', s, flags=re.M)
        s = nota(s, 'A ficha indica 154/2004. O art. 9º da 154/2003 derroga este ato sem enumerar os dispositivos. Seu revogador posterior, a Portaria 60/2009, não prevê repristinação.')
    elif chave == '74-2004':
        linhas = linhas_fonte(item)
        inicio = next(i for i, l in enumerate(linhas) if l.startswith('Artigo 2'))
        rios = '\n'.join(f'- **Art. 2º, caput, marcador {i}** {{#art2_cpt_mrc{i}}} {l}'
                          for i, l in enumerate(linhas[inicio+1:inicio+6], 1))
        s = re.sub(r'(?m)(^\*\*Art\. 2º, caput\*\* .*?:) Rio Caninana.*$',
                   lambda m: m[1] + '\n' + rios, s)
        s = s.replace(' Esta Portaria entra em vigor a partir da data de sua publicação.',
                      '\n\n**Disposição de vigência (sem numeração no original)** {#vigencia} Esta Portaria entra em vigor a partir da data de sua publicação.')
        s = re.sub(r'^- 6 parágrafo.*\n', '', s, flags=re.M)
    elif chave == '75-2005':
        linhas = linhas_fonte(item)
        i = linhas.index('CADASTRO DE ENTIDADES DE CARIDADE / BENEFICIENTES')
        s = separar_assinatura(s, linhas[i], bloco(1, 'ANEXO — Cadastro de entidades beneficiárias', linhas[i+1:]))
        s = campo(s, 'data_assinatura', '2005-04-25')
        s = trocar(s, 'de 27 de abril de 2005 {#portaria-iap-75-2005}', 'de 25 de abril de 2005 {#portaria-iap-75-2005}')
        s = nota(s, 'A epígrafe do anexo traz 25/05/2005, a assinatura transcrita informa 25/04/2005 e a data de assinatura do cadastro é 27/04/2005. Conferir no Diário Oficial.')
    elif chave == '75-2019':
        linhas = linhas_fonte(item)
        corpo = f'**Disposição (sem numeração no original)** {{#disposicao1}} {linhas[1]}'
        corpo = corpo.replace('LEI N. 6174, DE 16 DE NOVEMBRO DE 1970',
                              '[[lei-estadual-6174-1970|LEI N. 6174, DE 16 DE NOVEMBRO DE 1970]]')
        corpo += '\n\n' + linhas[2] + '\n\n' + '\n'.join(
            f'- **Relação de licenças, linha {i}** {{#disposicao1_mrc{i}}} {l}'
            for i, l in enumerate(linhas[6:9], 1))
        corpo += f'\n\n**Fecho** {{#fecho}} {linhas[9]}\n\n**Assinaturas** {{#assinaturas}} ' + ' – '.join(linhas[11:])
        s = re.sub(r'(?ms)^\*\*Preâmbulo\*\* .*?(?=^## Relação)', lambda _: corpo + '\n\n---\n\n', s)
        s = re.sub(r'^- O ato não tem artigos: .*\n', '', s, flags=re.M)
        s = nota(s, 'Ato individual de pessoal selecionado conforme a faixa e a ordem da fila do SIA. A ficha apresenta duas linhas de cabeçalho para o mesmo quadro.')
    elif chave == '78-2013':
        s = nota(s, 'Conferir a revogação tácita decorrente da Portaria IAP 46/2015. Esta portaria fixa 15 de abril para a colheita, e a 46/2015 passa a adotar 1º de abril.')
    return s


def atualizar_zoneamento(s, slug):
    autor = BASE + '67-2014'
    if autor in s:
        return s
    anteriores = [BASE + '215-2011'] if slug == BASE + '5-2002' else []
    s = efeito(s, 'alterado_por', anteriores + [autor])
    itens = '\n'.join(f'- {m}: de {z} para Z5 ([[{autor}#art{a}]]).' for m, z, a in ZONAS)
    mudanca = f'**Alteração do zoneamento pela [[{autor}#art1]]** #redacao-alterada\n\n' + itens
    s = trocar(s, '**Texto pendente de conferência** #anexo-pendente',
               f'**Texto pendente de conferência** #anexo-pendente\n\n{mudanca}')
    if slug == BASE + '5-2002':
        s = trocar(s, 'texto: compilado (atualizado até portaria-iap-215-2011)', f'texto: compilado (atualizado até {autor})')
        s = re.sub(r'(?m)^(\| \[\[portaria-iap-215-2011#art1\]\].*\|)$',
                   rf'\1\n| [[{autor}#art1]] | Zoneamento | Mudanças de zona em Sertaneja, Rancho Alegre e Leópolis |', s)
    else:
        s = historico(s, autor, 'Anexo III', 'Alteração de zonas em Sertaneja, Rancho Alegre e Leópolis')
    return s


def main():
    dados = {a: (tags, termos) for a, tags, termos in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    pasta = RAIZ / 'normas'
    def ler(slug):
        return (pasta / (slug + '.md')).read_text(encoding='utf-8')

    textos = {BASE + a: revisar(a, campo(ler(BASE + a), 'tags', '[' + ', '.join(sorted(tags.split())) + ']'),
                              fila[BASE + a]) for a, (tags, _) in dados.items()}
    for alvo, origem, artigo in (('61-2015', '64-2015', 'art3'), ('52-2003', '67-2003', 'disposicao3')):
        slug, autor = BASE + alvo, BASE + origem
        s = ler(slug)
        if f'[[{autor}#{artigo}]]' not in s:
            s = revogada(s, autor, artigo, 'Revogação expressa.')
        textos[slug] = s

    slug = BASE + '28-2003'
    textos[slug] = re.sub(r'(?m)^(> \*\*Situação:\*\* .*)$', lambda m: m[1].replace(
        '[[portaria-iap-67-2003]]', '[[portaria-iap-67-2003#disposicao3]]'), ler(slug))
    for alvo in ('5-2002', '215-2011'):
        slug = BASE + alvo
        textos[slug] = atualizar_zoneamento(ler(slug), slug)

    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-023',
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
