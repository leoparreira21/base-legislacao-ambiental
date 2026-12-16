"""Revisão reaplicável das portarias IAT do cx-026."""
from cx_003 import modelo, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_019 import historico
from cx_021 import linhas_fonte, listas
from cx_025 import remover_notas_parser
from cx_026_idhm import RANKING
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, sia, trocar

BASE = 'portaria-iat-'
DADOS = """
1273-2026;estagio-probatorio;avaliacao especial de desempenho | estagio probatorio
128-2021;laboratorio;cadastro de laboratorio | ensaios ambientais
129-2021;outorga recursos-hidricos;sigarh | outorga
137-2021;pacuera;uhe parigot de souza | consulta publica | pacuera
138-2024;estagio-probatorio;avaliacao especial de desempenho | estagio probatorio
139-2026;plano-manejo unidade-conservacao;parque estadual de santa clara | plano de manejo
142-2020;licenciamento-ambiental;ilha do mel | materiais de construcao | termo de anuencia
145-2024;licenciamento-ambiental;priorizacao | idhm | municipio
146-2021;outorga recursos-hidricos;ribeirao hong kong | area critica | nova aurora
147-2021;outorga recursos-hidricos;corrego pinhalzinho segundo | area critica | umuarama
15-2021;pra sicar;cadastro ambiental rural | programa de regularizacao ambiental
152-2024;;realocacao de servidora
152-2026;plano-manejo unidade-conservacao;parque estadual salto sao francisco da esperanca | plano de manejo
154-2026;fiscalizacao;ilha do mel | veiculos eletricos
156-2020;captacao pesca recursos-hidricos;rio despique | interdicao | uso da agua
156-2022;recursos-hidricos termo-compromisso;termos de compromisso | bacia hidrografica | curitiba
157-2020;pesca recursos-hidricos;pesca artesanal | cotas hidricas | estiagem
16-2020;licenciamento-ambiental;suspensao | portaria iap 303 de 2019
160-2026;reservatorio zoneamento;uhe chavantes | chacaras de lazer | hotel e pousada
162-2025;;fiscalizacao de contrato
"""
EMENTAS = {
    '1273-2026': 'Regulamenta a Avaliação Especial de Desempenho de Estágio Probatório no IAT.',
    '137-2021': 'Designa responsáveis e disciplina a realização da consulta pública sobre o PACUERA da UHE Governador Parigot de Souza.',
    '152-2024': 'Designa servidora do IAT para exercer suas atividades na Secretaria de Estado do Turismo.',
    '154-2026': 'Estabelece regras temporárias para o uso de veículos elétricos na Ilha do Mel.',
    '160-2026': 'Revoga três itens sobre usos permitidos no entorno do reservatório da UHE Chavantes.',
    '162-2025': 'Designa servidores para acompanhar e fiscalizar contrato e identifica os setores receptores.',
}
PUBLICACOES = {
    '1273-2026': ('2026-12-02', '12281', 53),
    '128-2021': ('2021-04-23', '10920', 75),
    '129-2021': ('2021-04-26', '10921', 99),
    '137-2021': ('2021-05-04', '10927', 55),
    '138-2024': ('2024-04-24', '11646', 30),
    '145-2024': ('2024-04-30', '11650', 35),
    '146-2021': ('2021-05-10', '10931', 47),
    '147-2021': ('2021-05-10', '10931', 48),
    '152-2026': ('2026-03-05', '12099', 60),
    '154-2026': ('2026-03-05', '12099', 54),
    '156-2022': ('2022-05-16', '11176', 103),
    '160-2026': ('2026-03-06', '12100', 39),
}
MODELOS_2026 = (
    'termo de ciência', 'formulário individual de avaliação especial de desempenho de estágio probatório',
    'formulário de relatório final da avaliação', 'formulário de pedido de reconsideração',
    'formulário de recurso', 'minuta de portaria de declaração de estabilidade',
)
MODELOS_2024 = (
    'termo de ciência', 'ficha individual de avaliação especial de desempenho de estágio probatório',
    'ficha de autoavaliação de desempenho de estágio probatório', 'relatório final da avaliação',
    'pedido de reconsideração', 'recurso da avaliação', 'quadro de sugestões e acompanhamento',
    'minuta de portaria de declaração de estabilidade',
)
PLANOS = {
    '139-2026': ('Plano de Manejo do Parque Estadual de Santa Clara',
                 'https://www.iat.pr.gov.br/Pagina/Plano-de-Manejo-Parque-Estadual-de-Santa-Clara'),
    '152-2026': ('Plano de Manejo do Parque Estadual Salto São Francisco da Esperança',
                 'https://www.iat.pr.gov.br/Pagina/Plano-de-Manejo-Parque-Estadual-Salto-Sao-Francisco-da-Esperanca'),
}
MAPAS = {
    '146-2021': 'ANEXO ÚNICO — Área crítica do Ribeirão Hong Kong',
    '147-2021': 'ANEXO ÚNICO — Área crítica do Córrego Pinhalzinho Segundo',
}
CHAVANTES = 'portaria-iap-230-2004'
ITENS_REVOGADOS = ((5, 5), (6, 4), (7, 7))
DIR_2024 = 'https://www.iat.pr.gov.br/sites/agua-terra/files/documento/2024-04/'


def publicacao(s, chave):
    data, edicao, pagina = PUBLICACOES[chave]
    linha = re.search(r'^data_assinatura: .*$', s, re.M)[0]
    s = re.sub(r'^data_publicacao: .*\n', '', s, flags=re.M)
    s = trocar(s, linha, linha + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"')
    return re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)


def idhm(s):
    linhas = []
    for numero, municipio, indice in (l.split('|') for l in RANKING.strip().splitlines()):
        destaque = ' | Destaque no original: sim' if int(numero) >= 340 else ''
        linhas.append(f'- **Anexo I, Tabela 1, linha {numero}** {{#anexo1_tab1_lin{numero}}} '
                      f'Município: {municipio} | IDHM 2010: {indice} | Posição: {numero}{destaque}')
    anexos = ('### ANEXO I — Ranking do Índice de Desenvolvimento Humano Municipal {#anexo1}\n\n' +
              '\n'.join(linhas) + '\n\nFonte indicada no quadro: PNUD, IPEA, FJP.\n\n' +
              '### ANEXO II — Mapa dos 60 menores índices de desenvolvimento humano municipal {#anexo2}\n\n' +
              f'Mapa oficial do IDHM de 2010: {DIR_2024}ANEXO_2_MAPA_IDHM.pdf\n\n')
    s = separar_assinatura(s, 'ANEXO I', anexos)
    return nota(s, f'O Anexo I tem 399 linhas. O destaque visual das posições 340 a 399 foi registrado em texto. Conferência no PDF oficial: {DIR_2024}ANEXO_1_IDHM_2010.pdf')


def modelos_aedep(s, chave, linhas):
    if chave == '1273-2026':
        formas, url = MODELOS_2026, linhas[-1].split('Anexos no link: ', 1)[1]
        s = re.sub(r'(?m)(^\*\*Assinaturas\*\* .*?) – Anexos no link: .*$', r'\1', s)
        insere = acrescentar_anexos
    else:
        formas, url = MODELOS_2024, DIR_2024 + 'Portaria_138-2024_Anexos.pdf'
        i = next(i for i, l in enumerate(linhas) if l.startswith('Anexos disponíveis'))
        def insere(s, a):
            return separar_final(s, 33, linhas[i-2:i], a)
    a = ''.join(modelo(n, f'ANEXO {n}', t) for n, t in enumerate(formas, 1))
    s = nota(insere(s, a), 'Modelos conferidos no PDF oficial: ' + url)
    return remover_notas_parser(s, r'O texto cita anexo\(s\)|3 parágrafo')


def revisar(chave, s, item):
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in PUBLICACOES:
        s = publicacao(s, chave)
    if chave in ('1273-2026', '138-2024'):
        s = modelos_aedep(s, chave, linhas_fonte(item))
    elif chave == '128-2021':
        s = s.replace('[[decreto-estadual-6514-2008|', '[[decreto-federal-6514-2008|')
    elif chave == '129-2021':
        s = nota(s, 'O art. 1º fixa a adoção do SIGARH a partir de 15/05/2021.')
    elif chave in PLANOS:
        titulo, fonte = PLANOS[chave]
        s = acrescentar_anexos(s, pendente(1, titulo, 'Plano publicado pelo IAT: ' + fonte))
        s = nota(s, 'A ficha contém o ato de homologação. O plano aprovado segue pendente de transcrição.')
    elif chave == '142-2020':
        linhas = linhas_fonte(item)
        a, b = next(l for l in linhas if l.startswith('I-A '))[2:], next(l for l in linhas if l.startswith('II-O '))[3:]
        s = re.sub(r'(?m)(^\*\*Art\. 1º, § 1º\*\* .*?:) I-A .*$', r'\1', s)
        r = re.search(r'(?m)^\*\*Art\. 1º, § 1º\*\* .*$', s)[0]
        s = trocar(s, r, r +
                   f'\n- **Art. 1º, § 1º, inciso I** {{#art1_par1_inc1}} {a}\n- **Art. 1º, § 1º, inciso II** {{#art1_par1_inc2}} {b}')
        s = remover_notas_parser(s, r'2 parágrafo')
    elif chave == '145-2024':
        s = idhm(s)
    elif chave in MAPAS:
        s = acrescentar_anexos(s, pendente(1, MAPAS[chave]))
        s = nota(s, 'O art. 1º fornece as coordenadas. O mapa mencionado no dispositivo não foi reproduzido pela ficha.')
    elif chave == '152-2024':
        s = nota(s, 'O art. 2º faz retroagir os efeitos a 20/03/2024.')
    elif chave == '156-2022':
        s = acrescentar_anexos(s, pendente(1, 'ANEXO I — Distribuição dos termos de compromisso') +
                              pendente(2, 'ANEXO II — Cronograma de análise'))
    elif chave == '16-2020':
        s = efeito(s, 'altera', ['portaria-iap-303-2019'])
        s = nota(s, 'A suspensão fica condicionada à conclusão da análise da proposta de Termo de Ajuste de Gestão pelo TCE-PR.')
    elif chave == '160-2026':
        s = listas(s, 'art1_cpt', 'Art. 1º, caput', ' - ')
        for art, item in ITENS_REVOGADOS:
            rotulo = f'Artigo {art}º, inciso I, item {item}'
            s = trocar(s, rotulo, f'[[{CHAVANTES}#art{art}_cpt_inc1_ite{item}|{rotulo}]]')
        s = remover_notas_parser(s, r'3 parágrafo')
        s = nota(s, 'Embora a parte inicial do art. 1º diga “os artigos”, a lista individualiza três itens. A compilação revoga somente os itens identificados.')
    return s


def compilar_chavantes(s):
    autor = BASE + '160-2026'
    if autor in s:
        return s
    s = efeito(s, 'alterado_por', ['portaria-iap-91-2005', autor])
    s = campo(s, 'texto', f'compilado (atualizado até {autor})')
    for art, item in ITENS_REVOGADOS:
        id_ = f'art{art}_cpt_inc1_ite{item}'
        s, total = re.subn(rf'(?m)^(.*{{#{id_}}} ).*$', rf'\1Revogado pelo art. 1º da [[{autor}#art1]]. #revogado', s)
        assert total == 1
        titulo = f'###### Art. {art}º {{#art{art}}}'
        antigo = f'{titulo}\n\nAlterações: [[portaria-iap-91-2005#art2]].'
        if antigo in s:
            s = trocar(s, antigo, antigo[:-1] + f', [[{autor}#art1]].')
        else:
            s = trocar(s, titulo, titulo + f'\n\nAlterações: [[{autor}#art1]].')
    s = re.sub(r'(?m)^(\| \[\[portaria-iap-91-2005#art2\]\].*\|)$',
               rf'\1\n| [[{autor}#art1]] | Itens dos arts. 5º, 6º e 7º | Revogação parcial |', s)
    return s


def suspender_303(s):
    autor = BASE + '16-2020'
    if autor in s:
        return s
    s = efeito(s, 'alterado_por', [autor])
    s = re.sub(r'(?m)^(> \*\*Ementa[^\n]*\n)', lambda m: m[1] +
               f'\n> **Vigência:** Suspensa pelo art. 1º da [[{autor}#art1]] até a conclusão da análise da proposta de TAG pelo TCE-PR.\n', s, count=1)
    s = historico(s, autor, 'Toda a portaria', 'Suspensão condicionada à conclusão da análise da proposta de TAG')
    return re.sub(r'^texto: compilado[^\n]*\n', '', s, flags=re.M)


def main():
    dados = {a: (tags, termos) for a, tags, termos in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    pasta = RAIZ / 'normas'
    def ler(slug):
        return (pasta / (slug + '.md')).read_text(encoding='utf-8')

    textos = {BASE + a: revisar(a, campo(ler(BASE + a), 'tags', '[' + ', '.join(sorted(tags.split())) + ']'), fila[BASE + a])
              for a, (tags, _) in dados.items()}
    textos[CHAVANTES] = compilar_chavantes(ler(CHAVANTES))
    alvo = 'portaria-iap-303-2019'
    textos[alvo] = suspender_303(ler(alvo))
    descartes = {
        'portaria-iat-410-2024': BASE + '1273-2026', 'portaria-iat-376-2022': BASE + '138-2024',
        'portaria-iap-71-2017': BASE + '142-2020', 'portaria-iap-59-2018': BASE + '128-2021',
    }
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-026', descartes,
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
