"""Anexos da Portaria IAT 404/2025, conferidos no PDF oficial."""

FONTE_AGROINDUSTRIA = (
    'https://www.iat.pr.gov.br/sites/agua-terra/files/documento/'
    '2025-08/Portaria_404-2025-Anexos_RLA.pdf'
)

NOTA_AGROINDUSTRIA = (
    'Os quatro anexos foram conferidos no PDF oficial de sete páginas. Os Anexos I e II '
    'são modelos. A relação do Anexo III continua na página 6, sem mudança de categoria '
    'na transição. O fluxograma do Anexo IV está em imagem na página 7 e foi transcrito '
    'na ordem das etapas e dos ramos de decisão. '
    f'Fonte: {FONTE_AGROINDUSTRIA}'
)

ATIVIDADES = (
    ('1) Agroindústrias de Origem Vegetal.', (
        ('a) Cereais, Grãos e Oleaginosas:', (
            'i) Beneficiamento e armazenagem de grãos;',
            'ii) Moagem de trigo e milho;',
            'iii) Fecularias e Farinheiras;',
            'iv) Fabricação de farelos e subprodutos.',
        )),
        ('b) Frutas e Hortaliças:', (
            'i) Processamento de frutas (polpas congeladas, sucos, geleias, compotas);',
            'ii) Produção de frutas secas e desidratadas;',
            'iii) Conservas vegetais (palmito, ervilha, milho, picles).',
        )),
        ('c) Raízes e Tubérculos:', (
            'i) Fecularias;',
            'ii) Farinheiras;',
            'iii) Produção de polvilho doce e azedo.',
        )),
        ('d) Cafés, Chás e Bebidas:', (
            'i) Torrefação e moagem de café;',
            'ii) Fabricação de chás e infusões naturais.',
        )),
        ('e) Tomate e Produtos Derivados:', (
            'i) Fabricação de molhos, extratos, polpas e catchup a partir do tomate.',
        )),
        ('f) Malteação de Cereais:', (
            'i) Produção de malte a partir de cevada e outros cereais.',
        )),
    )),
    ('2) Agroindústrias de Origem Animal:', (
        ('a) Abate e Processamento de Carnes:', (
            'i) Abatedouros;',
            'ii) Frigoríficos;',
            'iii) Desossa e cortes especiais;',
            'iv) Embutidos e defumados;',
            'v) Subprodutos do abate;',
            'vi) Filetagem, congelamento, defumação de peixes.',
        )),
        ('b) Laticínios', (
            'i) Pasteurização de leite;',
            'ii) Produção de queijos, manteiga, iogurtes, doces de leite;',
            'iii) Fabricação artesanal de derivados do leite.',
        )),
        ('c) Outros', (
            'i) Fábrica de rações;',
            'ii) Produção de ovos líquidos pasteurizados;',
            'iii) Produção de ovos em pó e clara desidratada;',
            'iv) Incubatório.',
        )),
    )),
)

# Os recuos reproduzem a ligação pelas setas entre caixas e respostas.
FLUXO = (
    (0, 'APRESENTAÇÃO AO IAT DOS DOCUMENTOS E INFORMAÇÕES REFERENTES A SOLICITAÇÃO DE DISPENSA '
        'DE IMPERMEABILIZAÇÃO DAS LAGOAS CONFORME ART. 7. PRAZO: ATÉ 18 MESES'),
    (0, 'O RELATÓRIO CONCLUSIVO INDICOU QUE HÁ INFILTRAÇÃO NAS LAGOAS?'),
    (1, 'SIM → INICIAR A IMPERMEABILIZAÇÃO DE MODO A ATENDER AOS PRAZOS ESTABELECIDOS NO ART. 4º. '
        'APRESENTAR AO IAT O PROJETO DE IMPERMEABILIZAÇÃO CONFORME ART. 5º.'),
    (1, 'NÃO → ANÁLISE TÉCNICA DOS DOCUMENTOS E INFORMAÇÕES POR TÉCNICO DO IAT. '
        'SE IDENTIFICADA NECESSIDADE DE DOCUMENTAÇÃO E INFORMAÇÕES COMPLEMENTARES, O TÉCNICO DO IAT '
        'IRÁ SOLICITA-LAS PELO PROTOCOLO DA SOLICITAÇÃO DE DISPENSA DE IMPERMEABILIZAÇÃO DE LAGOAS.'),
    (2, 'APÓS ANÁLISE TÉCNICA, FOI CONSTATADA A NECESSIDADE DE IMPERMEABILIZAÇÃO DEVIDO A '
        'CONSTATAÇÃO DE INFILTRAÇÃO OU POR INSUFICIÊNCIA DE EVIDÊNCIAS?'),
    (3, 'NÃO → CONTINUIDADE DO MONITORAMENTO CONFORME ESTABELECIDO NO ART. 7º'),
    (3, 'SIM → INICIAR A IMPERMEABILIZAÇÃO. PRAZO 1ª LAGOA A SER DEFINIDO APÓS ANÁLISE, '
        'NÃO PODENDO EXCEDER 01 ANO. PRAZO PARA A 2ª E DEMAIS LAGOAS CONFORME ART. 4º.'),
)


def _linhas_anexo(numero, romano, entradas):
    return '\n'.join(
        f'{"  " * nivel}- **Anexo {romano}, linha {i}** {{#anexo{numero}_lin{i}}} {texto}'
        for i, (nivel, texto) in enumerate(entradas, 1)
    )


def anexos_agroindustria(item, linhas):
    """Devolve as quatro seções para inserção na norma mãe."""
    assert item['arquivo'] == 'portaria-iat-404-2025'
    assert any('Portaria_404-2025-Anexos_RLA.pdf' in linha for linha in linhas)

    entradas = []
    for origem, categorias in ATIVIDADES:
        entradas.append((0, origem))
        for categoria, atividades in categorias:
            entradas.append((1, categoria))
            entradas.extend((2, atividade) for atividade in atividades)

    secoes = (
        '### ANEXO I — Requerimento de Licenciamento Ambiental – RLA {#anexo1}\n\n'
        'Modelo de requerimento de licenciamento ambiental.\n\n'
        '### ANEXO II — Cadastro Simplificado de Obras Diversas – COD {#anexo2}\n\n'
        'Modelo de cadastro simplificado de obras diversas.\n\n'
        '### ANEXO III — Relação das Atividades Agroindustriais {#anexo3}\n\n'
        f'{_linhas_anexo(3, "III", entradas)}\n\n'
        '### ANEXO IV — Fluxo de Solicitação de Dispensa de Impermeabilização de Lagoas {#anexo4}\n\n'
        f'{_linhas_anexo(4, "IV", FLUXO)}\n\n'
    )
    return secoes, {}
