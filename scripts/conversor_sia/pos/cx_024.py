"""Revisão reaplicável das portarias IAP do cx-024."""
from cx_003 import bloco, diretriz, modelo, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_019 import historico
from cx_021 import linhas_fonte, listas
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
79-2011;licenciamento-ambiental reserva-legal;averbacao de reserva legal | licenciamento ambiental
79-2015;licenciamento-ambiental sicar;cadastro ambiental rural | car ativo
80-2014;fiscalizacao;interdicao | toledo
81-2015;fiscalizacao multa processo-administrativo;reincidencia | agravamento de penalidade
83-2010;licenciamento-ambiental;renovacao automatica | consultores ambientais
83-2018;pesquisa-cientifica unidade-conservacao;autorizacao de pesquisa | unidade de conservacao
85-2006;;
85-2009;pesca;rede de espera | faixa litoranea
87-2004;reservatorio zoneamento;salto caxias | ocupacao do reservatorio
87-2007;plano-manejo unidade-conservacao;horto florestal de jacarezinho | plano de manejo
88-2003;impacto-ambiental licenciamento-ambiental;eia | rima | rap | licenciamento estrategico
88-2004;unidade-conservacao;parque estadual do monge | conselho consultivo
89-2005;recursos-hidricos;rio sao joao | uso da agua
90-2004;licenciamento-ambiental reservatorio zoneamento;uhe taquarucu | zoneamento de reservatorio
90-2013;armazenamento-temporario licenciamento-ambiental transbordo-residuos;armazenamento temporario | transbordo de residuos
90-2017;sicar;cadastro ambiental rural | comite tecnico
91-2005;reservatorio zoneamento;uhe chavantes | chacaras de lazer | pousadas
92-2016;pesca;pesca amadora | pesca profissional | rio ivai
94-2015;;
96-1996;serflor;cadastro | materia prima florestal | serflor
"""
EMENTAS = {
    '79-2011': 'Disciplina a averbação da Reserva Legal nos procedimentos de licenciamento ambiental de competência do IAP.',
    '79-2015': 'Altera a exigência do Cadastro Ambiental Rural no licenciamento ambiental disciplinado pela Portaria IAP nº 97/2014.',
    '80-2014': 'Cessa os efeitos da interdição aplicada à Fabril Indústria e Comércio de Farinha Ltda. em Toledo.',
    '81-2015': 'Define critérios para o agravamento de penalidades por reincidência em infrações ambientais.',
    '85-2006': 'Torna sem efeito a Portaria IAP nº 80/2006.',
    '90-2013': 'Disciplina o licenciamento de empreendimentos de armazenamento temporário e transbordo de resíduos sólidos.',
    '91-2005': 'Acrescenta usos permitidos ao zoneamento do entorno do reservatório da UHE Chavantes.',
    '94-2015': 'Altera a representação do IAP prevista no art. 2º, inciso I, da Portaria IAP nº 63/2015.',
}
PUBLICACOES = {
    '79-2011': ('2011-05-02', '8456', 39),
    '79-2015': ('2015-05-11', '9448', 76),
    '80-2014': ('2014-04-25', '9193', 325),
    '81-2015': ('2015-05-12', '9449', 70),
    '90-2013': ('2013-04-01', '8927', 53),
    '90-2017': ('2017-06-06', '9960', 78),
    '92-2016': ('2016-05-24', '9704', 38),
    '94-2015': ('2015-06-03', '9465', 96),
}
ALVOS = {
    '90-2004': '18-2003',
    '91-2005': '230-2004',
}


def publicacao(s, chave):
    data, edicao, pagina = PUBLICACOES[chave]
    linha = re.search(r'^data_assinatura: .*$', s, re.M)[0]
    s = re.sub(r'^data_publicacao: .*\n', '', s, flags=re.M)
    s = trocar(s, linha, linha + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"')
    return re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)


def ajustar_anexos(s, chave, item, documentos):
    linhas = linhas_fonte(item)
    if chave == '83-2018':
        inicio = linhas.index('ANXO I')
        anexos = ''.join(modelo(n, f'ANEXO {n}', t) for n, t in enumerate((
            'solicitação de autorização de pesquisa', 'termo de compromisso do pesquisador',
            'renovação de autorização de pesquisa', 'solicitação de autorização para aula prática em unidade de conservação'), 1))
        s = separar_final(s, 20, linhas[inicio-2:inicio], anexos)
        s = re.sub(r'^- 100 parágrafo.*\n', '', s, flags=re.M)
        s = nota(s, 'Os quatro modelos aparecem após a assinatura na ficha. O Anexo I está grafado “ANXO I”.')
    elif chave == '90-2013':
        inicio = next(i for i, l in enumerate(linhas) if l.startswith('DIRETRIZES PARA AVALIAÇÃO'))
        anexo, arquivos = diretriz(item, 1, 'Avaliação de armazenamento temporário e transbordo de resíduos sólidos',
                                  linhas[inicio:], 'Reúne dados cadastrais, locacionais e técnicos para a avaliação de empreendimentos de armazenamento temporário e transbordo.',
                                  'armazenamento-temporario, transbordo-residuos', 'licenciamento-ambiental')
        documentos.update(arquivos)
        s = separar_final(s, 6, linhas[inicio-2:inicio], anexo)
        s = re.sub(r'^- (?:43 parágrafo|Conferência automática do parser: ID duplicado: art6).*\n', '', s, flags=re.M)
        s = nota(s, 'O roteiro técnico citado no art. 3º foi separado do art. 6º. A ficha lineariza os campos e as subdivisões dos formulários.')
    elif chave == '96-1996':
        i = linhas.index('ANEXO I')
        j = linhas.index('ANEXO II')
        a = (modelo(1, 'ANEXO I — Formulário A', 'cadastro de consumidor de matéria-prima de origem florestal') +
             bloco('1-instrucoes', 'Instruções de preenchimento do Anexo I', linhas[i+1:j]) +
             bloco(2, 'ANEXO II — Categorias de cadastramento no SERFLOR', linhas[j+1:]) +
             modelo(3, 'ANEXO III', 'certificado de registro no SERFLOR'))
        s = separar_assinatura(s, 'CERTIFICADO DE REGISTRO', a)
        s = re.sub(r'(?m)^(.*\{#anexo2_lin\d+\} )02\.07 Xaxim$', r'\g<1>02.07. #revogado', s)
        s = efeito(s, 'alterado_por', [BASE + '60-2007'])
        s = trocar(s, '### ANEXO II — Categorias de cadastramento no SERFLOR {#anexo2}',
                   '### ANEXO II — Categorias de cadastramento no SERFLOR {#anexo2}\n\n*(Categoria 02.07 excluída pelo art. 1º da [[portaria-iap-60-2007#art1]].)*')
        s = nota(s, 'A Portaria 60/2007 identifica a categoria “Fábrica de Artefatos de Xaxim” como 03.04. A tabela da ficha atribui 03.03 a Artefatos de xaxim e 03.04 a cavacos e similares. Conferir o código antes de compilar a segunda exclusão.')
        s = historico(s, BASE + '60-2007', 'Anexo II', 'Exclusão da categoria 02.07. Segunda categoria com código divergente.')
    return re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)


def revisar(chave, s, item, documentos):
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in PUBLICACOES:
        s = publicacao(s, chave)
    if chave in ALVOS:
        s = efeito(s, 'altera', [BASE + ALVOS[chave]])
    if chave in ('83-2018', '90-2013', '96-1996'):
        s = ajustar_anexos(s, chave, item, documentos)
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave == '79-2015':
        s = re.sub(r'(?m)(^\*\*Art\. 1º, caput\*\* .*?)art\. 12 da ', r'\1[[portaria-iap-97-2014#art12|art. 12]] da ', s)
        s = re.sub(r'(?m)(^\*\*Art\. 1º, caput\*\* .*?seguinte redação:) (.*)\n\n\*\*Art\. 1º, parágrafo único\*\* \{#art1_par1u\} (.*)$',
                   r'\1\n\n> **Nova redação do [[portaria-iap-97-2014#art12|art. 12]]** {#art1_cpt_alt1}\n> \2\n>\n> Parágrafo único – \3', s)
    elif chave == '80-2014':
        s = efeito(s, 'revoga', [])
        s = efeito(s, 'altera', [BASE + '64-2014'])
        s = re.sub(r'^- Revoga, segundo o próprio texto:.*$', '- Cessa a interdição da empresa identificada no art. 1º, estabelecida pela [[portaria-iap-64-2014]].', s, flags=re.M)
        s = re.sub(r'(?m)(^\*\*Art\. 3º, caput\*\* .*?revogadas as disposições em contrário\.).*$', r'\1', s)
        s = trocar(s, '## Relação com outras normas',
                   '**Assinaturas** {#assinaturas} Luiz Tarcisio Mossato Pinto – Diretor Presidente do Instituto Ambiental do Paraná\n\n---\n\n## Relação com outras normas')
        s = nota(s, 'A cessação é delimitada à empresa do art. 1º. Conferir a extensão do ato original antes de classificar como revogação integral.')
    elif chave == '81-2015':
        s = listas(s, 'art1_cpt', 'Art. 1º, caput', ' · ')
        s = re.sub(r'^- 4 parágrafo.*\n', '', s, flags=re.M)
    elif chave == '87-2004':
        s = nota(s, 'A ficha remete ao Decreto Estadual 1.502/1996 em referência ao regulamento do IAP. A aprovação desse regulamento consta do Decreto Estadual 1.502/1992.')
    elif chave == '87-2007':
        s = acrescentar_anexos(s, pendente(1, 'Plano de Manejo do Horto Florestal de Jacarezinho'))
        if ' · ' in re.search(r'(?m)^\*\*Art\. 4º, caput\*\* .*$', s)[0]:
            s = listas(s, 'art4_cpt', 'Art. 4º, caput', ' · ')
    elif chave == '90-2004':
        s = nota(s, 'O art. 1º introduz como complementações o final do art. 8º e os arts. 9º a 19 da Portaria 18/2003. O inciso I aparece seguido de reticências e o texto prossegue nos usos permissíveis e proibidos.')
    elif chave == '91-2005':
        s = s.replace('Portaria nº 230/2004/IAP/GP', '[[portaria-iap-230-2004|Portaria nº 230/2004/IAP/GP]]')
        s = s.replace('No Art. 6°', 'No [[portaria-iap-230-2004#art6|Art. 6°]]').replace(
            'No Art. 7°', 'No [[portaria-iap-230-2004#art7|Art. 7°]]')
    elif chave == '92-2016':
        s = s.replace('[[decreto-estadual-6514-2008|', '[[decreto-federal-6514-2008|')
        s = s.replace('[[decreto-estadual-5583-2005|', '[[decreto-federal-5583-2005|')
    return s


def compilar_car(s, linhas):
    origem = BASE + '79-2015'
    if f'[[{origem}#art1]]' in s:
        return s
    caput = next(l.split('seguinte redação: ', 1)[1] for l in linhas if l.startswith('Art. 1º'))
    paragrafo = next(l.split(' – ', 1)[1] for l in linhas if l.startswith('Parágrafo único'))
    for a, t in (('art12_cpt', caput), ('art12_par1u', paragrafo)):
        s = re.sub(rf'(?m)^(.*{{#{a}}} ).*$', lambda m: m[1] + t + ' #redacao-alterada', s)
    s = trocar(s, '###### Art. 12 {#art12}', f'###### Art. 12 {{#art12}}\n\nAlterações: [[{origem}#art1]].')
    s = efeito(s, 'alterado_por', [origem])
    return historico(s, origem, 'Art. 12', 'Nova redação do caput e do parágrafo único sobre registro no SICAR-PR e CAR Ativo')


def compilar_taquarucu(s, origem):
    autor = BASE + '90-2004'
    if f'[[{autor}#art8]]' in s:
        return s
    corpo = re.search(r'(?ms)^###### Art\. 9º \{#art9\}.*?(?=^---)', origem)[0].strip()
    corpo = re.sub(r'(?m)^(\*\*Art\..*?)$', r'\1 #incluido', corpo)
    corpo = re.sub(r'(?m)^(###### Art\. (\d+)[^\n]*)$', lambda m: m[1] +
                   f'\n\nAlterações: [[{autor}#art{m[2]}]].', corpo)
    linhas = re.search(r'(?m)^  - \*\*Art\. 8º, caput, inciso II, item 2.*$', s)[0]
    usos = ('Atividades de Extração Mineral (EM)', 'Reflorestamento com Espécies Nativas e Exóticas (RF)',
            'Atividades agrícolas e Pecuárias (AP)', 'Estruturas de Acesso à Água (AA)')
    itens = '\n'.join(f'  - **Art. 8º, caput, inciso II, item {i}** {{#art8_cpt_inc2_ite{i}}} {u} #incluido'
                      for i, u in enumerate(usos, 3))
    s = trocar(s, linhas, linhas + '\n' + itens + '\n- **Art. 8º, caput, inciso III** {#art8_cpt_inc3} Proibidos: Todos os demais usos. #incluido\n\n' + corpo)
    s = trocar(s, '###### Art. 8º {#art8}', f'###### Art. 8º {{#art8}}\n\nAlterações: [[{autor}#art8]].')
    s = efeito(s, 'alterado_por', [autor])
    s = efeito(s, 'revoga', [BASE + '201-2001'])
    return historico(s, autor, 'Arts. 8º a 19', 'Complementação do art. 8º e inclusão dos arts. 9º a 19')


def compilar_chavantes(s, linhas):
    autor = BASE + '91-2005'
    if f'[[{autor}#art2]]' in s:
        return s
    a = next(l.split('Item 5: “', 1)[1].rstrip('”;') for l in linhas if 'Item 5:' in l)
    b = next(l.split('Item 7: “', 1)[1] for l in linhas if 'Item 7:' in l)
    for art, n, t in ((6, 5, a), (7, 7, b)):
        inciso = re.search(rf'(?m)^- \*\*Art\. {art}º, caput, inciso II\*\* .+$', s)[0]
        s = trocar(s, inciso, f'  - **Art. {art}º, caput, inciso I, item {n}** {{#art{art}_cpt_inc1_ite{n}}} {t} #incluido\n' + inciso)
        linha = f'###### Art. {art}º {{#art{art}}}'
        s = trocar(s, linha, linha + f'\n\nAlterações: [[{autor}#art2]].')
    s = efeito(s, 'alterado_por', [autor])
    s = historico(s, autor, 'Arts. 6º e 7º', 'Inclusão dos itens 5 e 7, respectivamente, nos usos permitidos')
    return s.replace(f'[[{autor}#art1]]', f'[[{autor}#art2]]')


def main():
    dados = {a: (tags, termos) for a, tags, termos in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    pasta = RAIZ / 'normas'
    def ler(slug):
        return (pasta / (slug + '.md')).read_text(encoding='utf-8')

    textos, documentos = {}, {}
    for a, (tags, _) in dados.items():
        slug = BASE + a
        s = campo(ler(slug), 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
        textos[slug] = revisar(a, s, fila[slug], documentos)
    for slug, s in documentos.items():
        (pasta / 'anexos' / (slug + '.md')).write_text(s, encoding='utf-8')
    for a in ('136-2011', '35-2012', '62-2003'):
        slug = BASE + a
        s = ler(slug)
        autor, ancora = ('88-2003', 'disposicao3') if a == '62-2003' else ('90-2013', 'art6')
        if f'[[{BASE + autor}#{ancora}]]' not in s:
            s = revogada(s, BASE + autor, ancora, 'Revogação expressa.')
        textos[slug] = s
    textos[BASE + '97-2014'] = compilar_car(ler(BASE + '97-2014'), linhas_fonte(fila[BASE + '79-2015']))
    textos[BASE + '18-2003'] = compilar_taquarucu(ler(BASE + '18-2003'), textos[BASE + '90-2004'])
    textos[BASE + '230-2004'] = compilar_chavantes(ler(BASE + '230-2004'), linhas_fonte(fila[BASE + '91-2005']))
    descartes = {BASE + a: BASE + b for a, b in (
        ('80-2006', '85-2006'), ('202-2004', '89-2005'), ('167-2014', '90-2017'),
        ('168-2014', '90-2017'), ('175-2013', '90-2017'), ('246-2014', '90-2017'), ('71-2005', '91-2005'))}
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-024',
               descartes, incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
