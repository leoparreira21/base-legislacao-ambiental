"""Revisão reaplicável das portarias IAP do cx-021."""
from cx_003 import bloco, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos
from cx_019 import historico
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
43-2015;divida-ativa multa;execucao fiscal | divida ativa
44-2001;pesca;oleoduto olapa | vazamento de oleo | morretes
46-2001;impacto-ambiental;oleoduto olapa | vazamento de oleo | morretes
46-2008;;bens de consumo | bens permanentes
46-2015;produto-florestal-nao-madeireiro;pinhao | araucaria
46-2019;;escritorio regional de jacarezinho
47-2006;autorizacao-florestal;autorizacao florestal | pato branco
47-2012;produto-florestal-nao-madeireiro;pinhao | araucaria
48-2004;licenciamento-ambiental;ilha do mel | reforma | construcao
49-2002;;
49-2004;autorizacao-florestal;informacao de corte | desbaste
49-2005;auditoria;auditoria ambiental compulsoria | cadastro de auditores
49-2015;licenciamento-ambiental;licenca de operacao | fertilizantes
5-2002;licenciamento-ambiental reservatorio zoneamento;uhe capivara | zoneamento de reservatorio
50-2006;autorizacao-florestal lenha;material lenhoso | especies ameacadas
50-2007;produto-florestal-nao-madeireiro;pinhao | araucaria
51-2014;reservatorio zoneamento;canoas i | canoas ii | zoneamento de reservatorio
52-2003;licenciamento-ambiental;suspensao de licencas
52-2006;autorizacao-florestal;licenca ambiental de corte
54-2008;produto-florestal-nao-madeireiro;pinhao | araucaria
"""
EMENTAS = {
    '43-2015': 'Disciplina a cobrança de créditos em dívida ativa pelo IAP e os casos de dispensa de execução fiscal.',
    '44-2001': 'Restringe a pesca, as queimadas, o lazer aquático e a captação de água na área atingida pelo vazamento do oleoduto OLAPA.',
    '49-2015': 'Cancela licença de operação para atividade de logística e armazenamento de fertilizantes.',
    '51-2014': 'Substitui o mapa de zoneamento do entorno dos reservatórios das UHEs Canoas I e II.',
}
PUBLICACAO = {
    '43-2015': ('2015-04-01', '9423', ''),
    '46-2015': ('2015-03-30', '9421', '60'),
    '46-2019': ('2019-03-29', '10405', '77'),
    '47-2012': ('2012-04-03', '8685', '32'),
    '49-2015': ('2015-04-13', '9430', '54'),
}


def linhas_fonte(item):
    return sia.campos(sia.baixar(item['link']))['linhas']


def listas(s, ancora, rotulo, separador):
    padrao = rf'(?m)^(.*{{#{ancora}}} .*)$'
    def reescrever(m):
        caput, *itens = m[1].split(separador)
        assert itens
        return caput + ''.join(
            f'\n- **{rotulo}, marcador {i}** {{#{ancora}_mrc{i}}} {l}'
            for i, l in enumerate(itens, 1))
    s, total = re.subn(padrao, reescrever, s)
    assert total == 1
    return s


def auditoria(s, linhas):
    limites = [i for i, l in enumerate(linhas) if re.fullmatch(r'ANEXO [IVX]+', l)]
    assert len(limites) == 11
    anexos = ''.join(bloco(n, linhas[i], linhas[i + 1:j])
                     for n, (i, j) in enumerate(zip(limites, limites[1:] + [len(linhas)]), 1))
    s = separar_assinatura(s, 'ANEXO I', anexos)
    s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
    s = listas(s, 'art5_cpt', 'Art. 5º, caput', ' · ')
    s = re.sub(r'^- 7 parágrafo.*\n', '', s, flags=re.M)
    return nota(s, 'Os Anexos I a XI estavam após a assinatura no SIA. Os formulários conservam os campos e a numeração da ficha.')


def capivara(s, linhas):
    i = linhas.index('ANEXO I DA PORTARIA IAP Nº 005/2002')
    j = linhas.index('ANEXO II DA PORTARIA IAP Nº 005/2002')
    legenda = linhas.index('LEGENDA:', i)
    a = [f'### ANEXO I — {linhas[i+1]} {{#anexo1}}', '']
    for n, l in enumerate(linhas[i+3:legenda], 1):
        uso, *valores = l.split()
        assert len(valores) == 6
        colunas = ' | '.join(f'Z{z}: {v}' for z, v in enumerate(valores, 1))
        a.append(f'- **Anexo I, linha {n}** {{#anexo1_tab1_lin{n}}} Uso: {uso} | {colunas}')
    a.extend(['', bloco('1-legenda', 'Legenda do Anexo I', linhas[legenda+1:j])])
    a.extend([f'### ANEXO II — {linhas[j+1]} {{#anexo2}}', ''])
    fim = linhas.index('LEGENDA:', j)
    registros = []
    for l in linhas[j+3:fim]:
        if l.startswith('Z'):
            registros.append(l)
        else:
            registros[-1] += ' ' + l
    rotulos = ('Zona', 'TOM (%)', 'TIM (%)', 'CAM', 'AM (pavimentos)', 'RM (m)', 'AfM (m)', 'TML (m)', 'S (m²)')
    for n, l in enumerate(registros, 1):
        m = re.fullmatch(r'(Z\d) (\d+) (\d+) ([\d.,]+) (I – 02 II – 03 III – 04|\d+) ([\d.,]+) ([\d.,]+) ([\d.,]+) (.+)', l)
        assert m, l
        colunas = ' | '.join(f'{r}: {v}' for r, v in zip(rotulos, m.groups()))
        a.append(f'- **Anexo II, linha {n}** {{#anexo2_tab1_lin{n}}} {colunas}')
    a.extend(['', bloco('2-legenda', 'Legenda do Anexo II', linhas[fim+1:]),
              pendente(3, 'ANEXO III — Mapa das zonas da UHE Capivara',
                       '*(Substituído pelo art. 1º da [[portaria-iap-215-2011#art1]].)*')])
    s = separar_assinatura(s, linhas[i], '\n'.join(a))
    s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
    s = nota(s, 'A legenda do Anexo I traz “Os” para Parcelamento do Solo, enquanto o quadro e o articulado usam PS. A edição nº 8622 do DIOE e a ficha da Portaria 215/2011 não reproduzem o mapa substituto.')
    return historico(s, BASE + '215-2011', 'Anexo III', 'Substituição do mapa de zoneamento, pendente de transcrição')


def revisar(chave, s, item, tags):
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in PUBLICACAO:
        data, edicao, pagina = PUBLICACAO[chave]
        pub = f'Diário Oficial nº {edicao}' + (f', p. {pagina}' if pagina else '')
        linha = re.search(r'^data_assinatura: .*$', s, re.M)[0]
        s = trocar(s, linha, linha + f'\ndata_publicacao: {data}\npublicacao: "{pub}"')
        s = re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)
    if re.search(r'disposiç[õo]es (?:em )?contr[áa]ria?s?', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave == '44-2001':
        s = campo(s, 'data_publicacao', '2001-02-23')
        s = nota(s, 'O cabeçalho da transcrição indica DOE nº 5934, de 23/02/2001, e a ficha informa 19/02/2001.')
    elif chave == '46-2001':
        s = re.sub(r'(?m)^\*\*Disposição (\d+) \(sem numeração no original\)\*\* {#disposicao\d+} - (.*)$',
                   r'- **Comissão Técnica, integrante \1** {#disposicao\1} \2', s)
        s = nota(s, 'A relação SERVIDOR – MEIO foi formatada como lista. O ato não apresenta numeração de dispositivos.')
    elif chave == '49-2002':
        s = efeito(s, 'revoga', [BASE + '37-2001'])
        s = trocar(s, 'Revogar Portaria IAP nº 037, de ?? de ????? de 2001.',
                   'Revogar [[portaria-iap-37-2001|Portaria IAP nº 037, de ?? de ????? de 2001]].')
        s = nota(s, 'Na ficha, dia e mês do ato revogado são representados por pontos de interrogação. A data do ato revogador vem do cadastro.')
    elif chave == '49-2004':
        s = listas(s, 'art1_cpt_alia', 'Art. 1º, caput, alínea a', ' - ')
        s = re.sub(r'^- 5 parágrafo.*\n', '', s, flags=re.M)
        s = trocar(s, '[[lei-federal-6038-1981|Lei Federal nº 6.038, de 31 de agosto de 1981]]',
                   '[[lei-federal-6938-1981|Lei Federal nº 6.038, de 31 de agosto de 1981]]')
        s = nota(s, 'O preâmbulo cita a Lei Federal nº 6.038, de 31/08/1981. A data e a menção à Lei nº 7.804/1989 apontam para a Lei nº 6.938/1981.')
    elif chave == '49-2005':
        s = auditoria(s, linhas_fonte(item))
    elif chave == '5-2002':
        s = capivara(s, linhas_fonte(item))
    elif chave == '51-2014':
        s = efeito(s, 'altera', [BASE + '170-2006'])
        s = trocar(s, '[[#art2|2º]]', '[[portaria-iap-170-2006#art3_par1|2º]]')
        s = acrescentar_anexos(s, pendente(3, 'ANEXO III — Mapa do zoneamento dos reservatórios das UHEs Canoas I e II'))
        s = nota(s, 'O art. 1º remete ao § 1º do art. 2º da Portaria IAP nº 170/2006. O dispositivo relativo ao mapa é o § 1º do art. 3º. O SIA não reproduz o mapa substituto.')
    elif chave == '54-2008':
        s = trocar(s, '[[#art10|10]] da Portaria Normativa DC', '10 da Portaria Normativa DC')
        s = nota(s, 'O SIA apresenta “Artigo 10”, “Artigo 20”, “Artigo 30” e “Artigo 40”. Conferir se os zeros correspondem aos ordinais do original. A referência à Portaria Normativa DC pertence a outro ato.')
    if chave == '46-2015':
        s = nota(s, 'Conferir a extensão da revogação tácita das Portarias IAP 50/2007, 54/2008, 43/2010 e 47/2012. Elas fixam 15 de abril, e este ato fixa 1º de abril.')
    return s


def main():
    dados = dict((a, (tags, termos)) for a, tags, termos in (l.split(';') for l in DADOS.strip().splitlines()))
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    pasta = RAIZ / 'normas'
    def ler(slug):
        return (pasta / (slug + '.md')).read_text(encoding='utf-8')

    textos = {BASE + a: revisar(a, ler(BASE + a), fila[BASE + a], tags)
              for a, (tags, _) in dados.items()}
    for alvo, origem, ancora in (('145-2003', '48-2004', 'art5'), ('28-2003', '52-2003', 'disposicao2')):
        s = ler(BASE + alvo)
        s = re.sub(r'(?m)^(> \*\*Situação:\*\* .*)$', lambda m: m[1].replace(
            f'[[{BASE + origem}]]', f'[[{BASE + origem}#{ancora}]]'), s)
        textos[BASE + alvo] = s

    alvo, origem = BASE + '170-2006', BASE + '51-2014'
    s = ler(alvo)
    if origem not in s:
        s = efeito(s, 'alterado_por', [origem])
        s = re.sub(r'(?ms)(^### ANEXO III[^\n]*\n\n\*\*Texto pendente de conferência\*\* #anexo-pendente)',
                   rf'\1\n\n*(Substituído pelo art. 1º da [[{origem}#art1]].)*', s, count=1)
        s = historico(s, origem, 'Anexo III', 'Substituição do mapa de zoneamento, pendente de transcrição')
    textos[alvo] = s
    descartes = {BASE + a: BASE + b for a, b in (
        ('59-2014', '46-2015'), ('305-2018', '46-2019'), ('37-2001', '49-2002'),
        ('201-2001', '5-2002'), ('64-2006', '50-2007'))}
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-021',
               descartes, incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
