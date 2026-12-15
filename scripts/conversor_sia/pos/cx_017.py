"""Revisão reaplicável das portarias IAP do cx-017."""
from cx_003 import bloco, pendente
from cx_007 import marcadores, separar_assinatura
from cx_008 import acrescentar_anexos, lista
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
218-2005;pesca;baia de guaratuba | pesca com rede
219-2010;conselho-consultivo unidade-conservacao;estacao ecologica do caiua | conselho consultivo
220-2004;pesca;pesca profissional | tamanho minimo de peixe
220-2010;defeso pesca;piracema | defeso
220-2011;pesca;pesca profissional | pesca amadora | tamanho minimo de peixe
224-2004;unidade-conservacao voluntariado;programa de voluntariado
227-2007;compensacao-ambiental licenciamento-ambiental;medidas compensatorias | impacto ambiental
229-2015;licenciamento-ambiental reservatorio zoneamento;rosana | mapa do zoneamento
229-2016;fiscalizacao;manual de fiscalizacao | grupo de trabalho
23-2004;fauna;ilha do mel | animal domestico
23-2009;pneu residuo-solido;pneu inservivel | destinacao final
23-2017;licenciamento-ambiental taxa-ambiental;desarquivamento | taxa ambiental | sga
230-2004;licenciamento-ambiental reservatorio zoneamento;chavantes | zoneamento
233-2004;app reserva-legal;sisleg | agrupamento de municipios | reserva legal
234-2006;balneabilidade cianobacteria pesca;foz do areia | reservatorio | banho
234-2008;fauna;ilha do mel | animal domestico | cadastro
234-2009;plano-manejo unidade-conservacao;estacao ecologica do caiua | revisao de plano de manejo
234-2010;autorizacao-ambiental cana-de-acucar;usina de cana | uso agricola de residuos
237-2016;processo-administrativo;diretoria juridica | solicitacao | controle de atendimento
238-2014;;
"""
EMENTAS = {
    '229-2015': 'Altera o zoneamento ambiental da área de entorno do reservatório de Rosana, aprovado pela Portaria IAP nº 80/2005.',
    '229-2016': 'Institui grupo de trabalho para revisar e atualizar o Manual de Fiscalização do IAP.',
    '23-2009': 'Estabelece exceções à Resolução SEMA nº 57/2008 para a destinação de pneumáticos inservíveis.',
    '237-2016': 'Determina o encaminhamento de cópias de solicitações e respostas à Diretoria Jurídica e disciplina o controle do atendimento.',
    '238-2014': 'Revoga os efeitos da Portaria IAP nº 19, de 21 de janeiro de 2014.',
}
EDICOES = {
    '229-2016': ('2016-11-24', 9828, 69),
    '237-2016': ('2016-11-30', 9832, 109),
}


def revisar(chave, s, item, tags):
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in EDICOES:
        data, edicao, pagina = EDICOES[chave]
        s = re.sub(r'^(data_assinatura: [^\n]+)$',
                   lambda m: m[0] + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"',
                   s, count=1, flags=re.M)
    if re.search(r'disposiç[õo]es em contr[áa]rio|disposiç[õo]es contr[áa]rias', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave in ('219-2010', '234-2009'):
        s = trocar(s, '[[decreto-estadual-4340-2002|', '[[decreto-federal-4340-2002|')
    if chave in ('220-2011', '23-2017', '233-2004'):
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
    if chave == '218-2005':
        s = acrescentar_anexos(s, pendente(1, 'ANEXO I — Mapa da linha de pesca na Baía de Guaratuba'))
        s = nota(s, 'A ficha declara que o mapa não pôde ser disponibilizado. Atos posteriores da mesma baía têm pontos e condições diferentes. Conferir a sequência de vigência.')
    elif chave == '220-2004':
        s = trocar(s, '[[lei-estadual-9605-1988|', '[[lei-federal-9605-1998|')
        s = nota(s, 'A referência a 12/02/1988 no texto foi vinculada à Lei Federal 9.605 de 12/02/1998. Conferir a grafia na publicação e o alcance da Portaria IAP 220/2011 sobre este ato.')
    elif chave == '220-2011':
        i = linhas.index('ANEXO I')
        s = separar_assinatura(s, linhas[i], bloco(1, 'ANEXO I — Tamanhos mínimos para captura', linhas[i+1:]))
        s = trocar(s, '[[lei-estadual-96058-1988|', '[[lei-federal-9605-1998|')
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
        s = nota(s, 'O último artigo repete o número 3º na ficha. O Anexo I foi separado da assinatura e a grafia dos nomes das espécies foi mantida. A referência “9.6058, de 12 de fevereiro de 1988” foi vinculada à Lei Federal 9.605 de 1998.')
    elif chave == '224-2004':
        s = re.sub(r'(?m)^(?:data_publicacao|publicacao):.*\n', '', s)
        s = nota(s, 'O cabeçalho traz número e dia de publicação zerados. Conferir a edição do Diário Oficial.')
    elif chave == '229-2015':
        s = efeito(s, 'altera', [BASE + '80-2005'])
        s = acrescentar_anexos(s, pendente(1, 'ANEXO — Mapa do zoneamento do reservatório de Rosana'))
        s = nota(s, 'O mapa citado nos arts. 1º e 2º não aparece na ficha nem na página do DIOE que contém o ato. Compilar o mapa na Portaria 80/2005 quando localizado.')
    elif chave == '229-2016':
        s = nota(s, 'A ficha e a página 69 do Diário Oficial usam os rótulos “Artigo 10”, “20”, “30” e “40”. A grafia da publicação foi mantida.')
    elif chave == '23-2004':
        s = nota(s, 'As Portarias IAP 234/2008 e 17/2009 também tratam da entrada de animais na Ilha do Mel e adotam o critério de cadastro. Conferir o alcance da revogação tácita.')
    elif chave == '23-2009':
        s = nota(s, 'O marcador “Art. 1ºPara” da fonte foi separado. Os arts. 1º e 2º estabelecem exceções à aplicação da Resolução SEMA 57/2008.')
    elif chave == '23-2017':
        i = next(i for i, l in enumerate(linhas) if l.startswith('PORTE DO EMPREENDIMENTO'))
        s = lista(s, 'art2_cpt', linhas[i:i+6])
    elif chave == '230-2004':
        s = acrescentar_anexos(s, ''.join(pendente(n, f'ANEXO {r} — {t}') for n, (r, t) in enumerate(
            zip(('I', 'II', 'III'), ('Quadro de usos', 'Parâmetros de ocupação', 'Mapa das zonas')), 1)))
        s = nota(s, 'A ficha cita os quadros e mapa no art. 2º e não reproduz os anexos.')
    elif chave == '233-2004':
        i = next(i for i, l in enumerate(linhas) if l.startswith('SISLEG – SISTEMA ESTADUAL'))
        j = linhas.index('ANEXO II', i)
        a = pendente(1, 'ANEXO I — Mapa de agrupamento de municípios')
        a += pendente(2, 'ANEXO II — Listagem de municípios por agrupamento')
        a += bloco(3, 'ANEXO III — Áreas prioritárias para implantação de reservas legais', linhas[j+2:])
        s = separar_assinatura(s, linhas[i], a)
        s = nota(s, 'A ficha traz somente os títulos do mapa de agrupamento e da lista de municípios. Os quadros e a listagem de áreas prioritárias aparecem em sequência sem a imagem do mapa e com células linearizadas.')
        atos = ('100-1999', '207-2002', '54-2003', '128-2003', '135-2003')
        linha = next(l for l in s.splitlines() if '{#art36_cpt}' in l)
        refs = iter(atos)
        ligada = re.sub(r'nº \d+, de \d+ de \w+ de \d{4}', lambda m: f'[[{BASE}{next(refs)}|{m[0]}]]', linha)
        s = trocar(s, linha, ligada)
    elif chave == '234-2009':
        s = marcadores(s, 'art4_cpt', ' · ', 6)
        s = acrescentar_anexos(s, pendente(1, 'Revisão do plano de manejo da Estação Ecológica do Caiuá'))
        s = nota(s, 'A revisão aprovada integra o ato, mas não consta da ficha.')
    return s


def compilar(textos):
    for chave, autor, artigo in (
        ('187-2007', '227-2007', 'art5'), ('194-2004', '230-2004', 'art19'),
        ('100-1999', '233-2004', 'art36'), ('207-2002', '233-2004', 'art36'),
        ('135-2003', '233-2004', 'art36'),
    ):
        alvo = BASE + chave
        s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
        origem = BASE + autor
        if f'[[{origem}#{artigo}]]' not in s:
            if chave in ('100-1999', '207-2002'):
                s = nota(s, f'O dispositivo [[{origem}#{artigo}]] revoga expressamente este ato.')
                revogadores = set(re.findall(r'\[\[([a-z0-9-]+)', re.search(r'^revogado_por: .*$', s, re.M)[0]))
                s = efeito(s, 'revogado_por', revogadores | {origem})
            else:
                s = revogada(s, origem, artigo, 'Revogação expressa.')
        textos[alvo] = s
    alvo = BASE + '224-2007'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    origem = BASE + '234-2010'
    if f'[[{origem}#art2]]' not in s:
        s = efeito(s, 'alterado_por', [origem])
        s = trocar(s, '###### Art. 4º {#art4}',
                   f'###### Art. 4º {{#art4}}\n\n*(Revogado pelo art. 2º da [[{origem}#art2]].)*')
    textos[alvo] = s


def main():
    dados = {r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos = {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(chave, s, fila[a], tags)
    compilar(textos)
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-017',
               {BASE + a: BASE + r for a, r in (
                   ('54-2003', '233-2004'), ('128-2003', '233-2004'), ('19-2014', '238-2014'))},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
