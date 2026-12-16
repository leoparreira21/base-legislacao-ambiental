"""Quadros normativos dos anexos da Portaria IAT 12/2024, conferidos no PDF oficial."""

FONTE_FAUNA = (
    'https://www.iat.pr.gov.br/sites/agua-terra/files/documento/'
    '2024-01/Portaria_12_2024_ANEXOS.pdf'
)

NOTA_TRANSCRICAO_FAUNA = (
    'Os oito quadros foram transcritos do PDF de anexos do IAT. As tabelas dos anexos I, II e III '
    'continuam na página seguinte. Células mescladas foram repetidas em cada linha. Nos pontos '
    'do Anexo II em que a grade apresenta células separadas sem texto, elas foram marcadas '
    'como em branco no original.'
)

# O cabeçalho e as linhas de cada quadro seguem a ordem da publicação.
QUADROS = (
    ('I', 'Afugentamento e resgate de fauna', 'Área | Estágio sucessional | Supressão (ha) | Acompanhamento da supressão | Plano de trabalho de resgate de fauna | Estrutura atendimento | Autorização ambiental', r"""
ÁREA URBANA | Árvores Isoladas | Não se Aplica | Dispensado | Dispensado | Dispensado | Dispensado \*
ÁREA URBANA | Estágio Inicial | < 5,0 | Dispensado | Dispensado | Dispensado | Dispensado \*
ÁREA URBANA | Estágio Inicial | > 5,0 | Biólogo ou Médico Veterinário | Dispensado | Dispensado | Dispensado \*
ÁREA URBANA | Estágio Médio e Avançado | < 0,03 | Dispensado | Dispensado | Dispensado | Dispensado \*
ÁREA URBANA | Estágio Médio e Avançado | > 0,03 - 0,1 | Biólogo ou Médico Veterinário | Dispensado | Carta convênio com clínica veterinária | Dispensado \*
ÁREA URBANA | Estágio Médio e Avançado | > 0,1 - 1,0 | Biólogo ou Médico Veterinário | Obrigatório | Carta convênio com clínica veterinária | Obrigatório
ÁREA URBANA | Estágio Médio e Avançado | > 1,0 | Biólogo e Médico Veterinário | Obrigatório | Carta de aceite do convênio/parceria com clínica/hospital veterinário; Estrutura de base móvel em campo para atendimento dos animais injuriados. | Obrigatório
ÁREA RURAL | Árvores Isoladas | Não se aplica | Dispensado | Dispensado | Dispensado | Dispensado
ÁREA RURAL | Estágio Inicial | < 5,0 | Dispensado | Dispensado | Dispensado | Dispensado \*
ÁREA RURAL | Estágio Inicial | > 5,0 | Biólogo ou Médico Veterinário | Dispensado | Dispensado | Dispensado \*
ÁREA RURAL | Estágio Médio e Avançado | > 0,01 - 0,9 | Biólogo ou Médico Veterinário | Obrigatório | Carta convênio com clínica veterinária | Obrigatório
ÁREA RURAL | Estágio Médio e Avançado | 1 - 10 | Biólogo e Médico Veterinário | Obrigatório | Carta convênio com clínica veterinária Carta de aceite do convênio/parceria com clínica/hospital veterinário; Estrutura de base móvel em campo para atendimento dos animais injuriados. | Obrigatório
ÁREA RURAL | Estágio Médio e Avançado | 11 - 20 | Biólogo e Médico Veterinário | Obrigatório | Carta de aceite do convênio/parceria com clínica/hospital veterinário; Hospital de campanha para atendimento dos animais injuriados. | Obrigatório
ÁREA RURAL | Estágio Médio e Avançado | > 20 | Biólogo e Médico Veterinário | Obrigatório | Carta de aceite do convênio/parceria com clínica/hospital veterinário; Estrutura de Centro de Triagem de Animais Silvestres (CETAS) para atendimento dos animais injuriados. | Obrigatório
"""),
    ('II', 'Empreendimentos hidrelétricos', 'Empreendimentos | Potência (MW) | Alagamento (ha) | Índice de degradação ambiental | Modalidade da licença | Estudo | Levantamento | Monitoramento | Métodos de amostragem', r"""
MCH | 0 até 0,075 | 0 | NA | DLAE | Cadastro | Dispensado | Dispensado | Não se aplica
MGH | 0 até 0,075 | 0 até 0,5 | < 3 | DLAE | Cadastro | Dispensado | Dispensado | Não se aplica
MGH | [em branco no original] | 0 até 0,5 | >= 3 | LAC | PCA | 1 campanha | Pré-obra (2 campanhas) Instalação (1 campanha por ano de instalação) Operação (1 campanha por ano de operação/2 anos) | Métodos indiretos e diretos
CGH | > 0,50 até 1 | 0,5 a 5 | < 3 | LAC | PCA | 1 campanha | Pré-obra (2 campanhas) Instalação (1 campanha por ano de instalação) Operação (1 campanha por ano de operação /2 anos) | Métodos indiretos e diretos
CGH | [em branco no original] | [em branco no original] | >= 3 | LAS | PCA | 1 campanha | Pré-obra (2 campanhas) Instalação (1 campanha por ano de instalação) Operação (1 campanha por ano de operação /2 anos) | Métodos indiretos e diretos
[em branco no original] | > 1 até 5 | 5 a 50 | < 4 | LAS | PCA | 1 campanha | Pré-obra (2 campanhas) Instalação (1 campanha por ano de instalação) Operação (1 campanha por ano de operação /2 anos) | Métodos indiretos e diretos
[em branco no original] | [em branco no original] | [em branco no original] | >= 4 | LP/LI/LO | RAS | 2 Campanhas Sazonais | Pré-obra (1 campanha) Instalação (2 campanhas com intervalos trimestrais por ano de instalação) Operação (2 campanhas com intervalos trimestrais por ano de operação/2 anos) | Métodos indiretos e diretos
PCH | > 5 até 10 | > 50 até 100 | < 4 | LP/LI/LO | RAS | 2 Campanhas Sazonais | Pré-obra (2 campanhas) Instalação (2 campanhas com intervalos trimestrais por ano de instalação) Operação (2 campanhas com intervalos trimestrais por ano de operação/2 anos) | Métodos indiretos e diretos
PCH | [em branco no original] | [em branco no original] | >= 4 | LP/LI/LO | RAS | 2 Campanhas Sazonais | Pré-obra (2 campanhas) Instalação (2 campanhas com intervalos trimestrais por ano de instalação) Operação (2 campanhas com intervalos trimestrais por ano de operação/2 anos) | Métodos indiretos e diretos
PCH | > 10 até 30 | > 100 | < 4 | LP/LI/LO | EIA | 2 Campanhas Sazonais | Pré-obra (2 campanhas) Instalação (Campanhas com intervalos trimestrais por ano de instalação) Operação (campanhas com intervalos semestrais/4 anos) | Métodos indiretos e diretos
[em branco no original] | [em branco no original] | [em branco no original] | >= 4 | LP/LI/LO | EIA | 2 Campanhas Sazonais | Pré-obra (2 campanhas) Instalação (Campanhas com intervalos trimestrais por ano de instalação) Operação (campanhas com intervalos semestrais/4 anos) | Métodos indiretos e diretos
UHE | > 30 | > 300 | NA | LP/LI/LO | EIA | 2 Campanhas Sazonais | Pré-obra (2 campanhas) Instalação (campanhas com intervalos trimestrais por ano de instalação) Operação (campanhas com intervalos semestrais/4 anos) | Métodos indiretos e diretos
"""),
    ('III', 'Linha de transmissão e distribuição', 'Empreendimentos | Tensão (U) | Extensão (L) | Local | Estudo | Licenciamento | Levantamento | Monitoramento | Método de amostragem', r"""
LINHAS DE TRANSMISSÃO | U > 230 kV | TODAS | TODOS | EIA/RIMA | LP,LI e LO | 2 Campanhas Sazonais | Pré-obra (2 campanhas com intervalos trimestrais) Instalação (campanhas com intervalos trimestrais por ano de instalação) Operação (campanhas com intervalos semestrais por 4 anos) | Métodos indiretos e diretos
LINHAS DE TRANSMISSÃO | U = 230 kV | L > 10 km | LOCAL 1 | RAS | LP,LI e LO | 1 Campanha | Pré-obra (1 campanha) Instalação (2 campanhas com intervalos trimestrais por ano de instalação) Operação (2 campanhas com intervalos trimestrais por ano de operação/2 anos) | Métodos indiretos e diretos
LINHAS DE TRANSMISSÃO | U = 230 kV | L > 10 km | LOCAL 2 | EIA/RIMA | LP,LI e LO | 2 Campanhas Sazonais | Pré-obra (2 campanhas com intervalos trimestrais) Instalação (campanhas com intervalos trimestrais por ano de instalação) Operação (campanhas com intervalos semestrais/4 anos) | Métodos indiretos e diretos
LINHAS DE TRANSMISSÃO | U = 230 kV | L < = 10 km | LOCAL 1 | PCA | LAS | 1 Campanha | Pré-obra (1 campanha) Instalação (1 campanha por ano de instalação) Operação (1 campanha por ano de operação /2anos) | Métodos indiretos e diretos
LINHAS DE TRANSMISSÃO | U = 230 kV | L < = 10 km | LOCAL 2 | EIA/RIMA | LP,LI e LO | 2 Campanhas Sazonais | Pré-obra (2 campanhas com intervalos trimestrais) Instalação (campanhas com intervalos trimestrais por ano de instalação) Operação (campanhas com intervalos semestrais por 4 anos) | Métodos indiretos e diretos
LINHAS DE DISTRIBUIÇÃO | 69 kV < = U < 230 kV | L > 50 km | TODOS | RAS | LP,LI e LO | 2 Campanhas | Pré-obra (2 campanhas com intervalos trimestrais) Instalação (2 campanhas por ano de instalação) Operação (1 campanha por ano de operação /2anos) | Métodos indiretos e diretos
LINHAS DE DISTRIBUIÇÃO | 69 kV < = U < 230 kV | 10 km < L < = 50 km | LOCAL 1 | PCA | LAS | Dispensado | Dispensado | Não se aplica
LINHAS DE DISTRIBUIÇÃO | 69 kV < = U < 230 kV | 10 km < L < = 50 km | LOCAL 2 | RAS | LP,LI e LO | 1 Campanha | Pré-obra (2 campanha com intervalos trimestrais) Instalação (2 campanha com intervalos trimestrais por ano de instalação) Operação (1 campanha por ano de operação /2anos) | Métodos indiretos e diretos
LINHAS DE DISTRIBUIÇÃO | 69 kV < = U < 230 kV | L < = 10 km | LOCAL 1 | PCAS | LAS | Dispensado | Dispensado | Não se aplica
LINHAS DE DISTRIBUIÇÃO | 69 kV < = U < 230 kV | L < = 10 km | LOCAL 2 | PCA | LAS | 1 Campanha | Pré-obra (1 campanha) Instalação (1 campanha por ano de instalação) Operação (2 campanha por ano de operação /2anos) | Métodos indiretos e diretos
LINHAS DE DISTRIBUIÇÃO | U < 69 kV | TODAS | LOCAL 1 | Dispensado | DLAE | Dispensado | Dispensado | Não se aplica
LINHAS DE DISTRIBUIÇÃO | U < 69 kV | TODAS | LOCAL 2 | Projeto Básico | AA | Dispensado | Dispensado | Não se aplica
"""),
    ('IV', 'Empreendimentos viários', 'Empreendimentos | Licenciamento | Tipos do estudo | Levantamento | Monitoramento | Métodos de amostragem', r"""
VIÁRIOS | LP, LI, LO | EIA | 2 Campanhas Sazonais | Pré-obra (2 campanhas) Instalação (Campanhas com intervalos trimestrais durante a instalação) Operação (Campanhas com intervalos semestrais/4 anos) | Métodos indiretos e diretos
VIÁRIOS | LP, LI, LO | RAS | 2 Campanhas Sazonais | Pré-obra (2 campanhas com intervalos trimestrais) Instalação (2 campanhas com intervalos trimestrais por ano de instalação) Operação (1 campanha com intervalos semestrais /3anos) | Métodos indiretos e diretos
VIÁRIOS | LAS | PCA | 1 Campanha | Pré-obra (1 campanha) Instalação (1 campanha por ano de instalação) Operação (1 campanha por ano de operação/2 anos) | Métodos indiretos e diretos
VIÁRIOS | AA | PCAS | Dispensado | Dispensado | Não se aplica
"""),
    ('V', 'Empreendimentos imobiliários', 'Empreendimentos | Estudo ambiental | Licenciamento | Levantamento | Monitoramento | Métodos de amostragem', r"""
IMOBILIÁRIOS | EIA/ RIMA | Trifásico | 2 campanhas sazonais | Pré-obra (2 campanhas) Instalação (campanhas com intervalos trimestrais por ano de instalação) Operação (campanhas com intervalos semestrais por ano de operação/4 anos) | Métodos indiretos e diretos
IMOBILIÁRIOS | RAP | Trifásico - Com Supressão de Vegetação em Estágio Médio e Avançado | 1 Campanha | Pré-obra (1 campanha) Instalação (2 campanhas com intervalos trimestrais por ano de instalação) Operação (2 campanhas com intervalos semestrais por ano de operação/4 anos) | Métodos indiretos e diretos
IMOBILIÁRIOS | RAP | Trifásico - Sem Supressão de Vegetação em Estágio Médio e Avançado | Dispensado | Dispensado | Não se aplica
IMOBILIÁRIOS | - | LAS | Dispensado | Dispensado | Não se aplica
IMOBILIÁRIOS | - | AA | Dispensado | Dispensado | Não se aplica
"""),
    ('VI', 'Aterros sanitários e aterros de resíduos não perigosos', 'Empreendimentos | Licenciamento | Tipos do estudo | Levantamento | Monitoramento | Métodos de amostragem', r"""
ATERROS SANITÁRIOS E ATERROS DE RESÍDUOS NÃO PERIGOSOS | LP, LI, LO | EIA | 2 Campanhas Sazonais | Pré-obra (2 campanhas com intervalos trimestrais) Instalação (campanhas com intervalos trimestrais) Operação (campanhas com intervalos semestrais pelo tempo de vida do empreendimento) | Métodos indiretos e diretos
ATERROS SANITÁRIOS E ATERROS DE RESÍDUOS NÃO PERIGOSOS | LP, LI, LO | RAP | 1 Campanha | Pré-obra (1 campanha) Instalação (2 campanhas por ano de instalação) Operação (2 campanhas por ano de operação pelo tempo de vida do empreendimento) | Métodos indiretos e diretos
ATERROS SANITÁRIOS E ATERROS DE RESÍDUOS NÃO PERIGOSOS | AA | - | Dispensado | Dispensado | Não se aplica
"""),
    ('VII', 'Saneamento', 'Empreendimentos | Licenciamento | Tipos do estudo | Levantamento | Monitoramento | Métodos de amostragem', r"""
ESTAÇÃO DE TRATAMENTO DE EFLENTES (ETE), ESTAÇÃO DE TRATAMENTO DE ÁGUA (ETA), ESTAÇÕES ELEVATÓRIAS DE ESGOTO\*, EMISSÁRIOS, INTERCEPTORES\*, UNIDADES DE GERENCIAMENTO DE LODO, BARRAGEM DE REGULARIZAÇÃO DE VAZÃO | LP, LI, LO | EIA/ RIMA | 2 Campanhas Sazonais | Pré-obra (2 campanhas) Instalação (campanhas com intervalos trimestrais por ano de instalação) Operação (campanha semestrais por ano de operação/ 4 anos) | Métodos indiretos e diretos
ESTAÇÃO DE TRATAMENTO DE EFLENTES (ETE), ESTAÇÃO DE TRATAMENTO DE ÁGUA (ETA), ESTAÇÕES ELEVATÓRIAS DE ESGOTO\*, EMISSÁRIOS, INTERCEPTORES\*, UNIDADES DE GERENCIAMENTO DE LODO, BARRAGEM DE REGULARIZAÇÃO DE VAZÃO | LP, LI, LO | RAP/PCA | 1 Campanha | Pré- obra (1 campanha) Instalação (1 campanha por ano de instalação) Operação (1 campanha por ano de operação /2 anos) | Métodos indiretos e diretos
ESTAÇÃO DE TRATAMENTO DE EFLENTES (ETE), ESTAÇÃO DE TRATAMENTO DE ÁGUA (ETA), ESTAÇÕES ELEVATÓRIAS DE ESGOTO\*, EMISSÁRIOS, INTERCEPTORES\*, UNIDADES DE GERENCIAMENTO DE LODO, BARRAGEM DE REGULARIZAÇÃO DE VAZÃO | LAS - Com supressão de vegetação | PCAS | 1 Campanha | Pré- obra (1 campanha) Instalação (1 campanha por ano de instalação) Operação ( 1 campanhas por ano de operação / 1 ano | Métodos indiretos
ESTAÇÃO DE TRATAMENTO DE EFLENTES (ETE), ESTAÇÃO DE TRATAMENTO DE ÁGUA (ETA), ESTAÇÕES ELEVATÓRIAS DE ESGOTO\*, EMISSÁRIOS, INTERCEPTORES\*, UNIDADES DE GERENCIAMENTO DE LODO, BARRAGEM DE REGULARIZAÇÃO DE VAZÃO | LAS - Sem supressão de vegetação | PCAS | Dispensado | Dispensado | Não se aplica
ESTAÇÃO DE TRATAMENTO DE EFLENTES (ETE), ESTAÇÃO DE TRATAMENTO DE ÁGUA (ETA), ESTAÇÕES ELEVATÓRIAS DE ESGOTO\*, EMISSÁRIOS, INTERCEPTORES\*, UNIDADES DE GERENCIAMENTO DE LODO, BARRAGEM DE REGULARIZAÇÃO DE VAZÃO | AA | Não se aplica | Dispensado | Dispensado | Não se aplica
ESTAÇÃO DE TRATAMENTO DE EFLENTES (ETE), ESTAÇÃO DE TRATAMENTO DE ÁGUA (ETA), ESTAÇÕES ELEVATÓRIAS DE ESGOTO\*, EMISSÁRIOS, INTERCEPTORES\*, UNIDADES DE GERENCIAMENTO DE LODO, BARRAGEM DE REGULARIZAÇÃO DE VAZÃO | Dispensados de Licenciamento | Não se aplica | Dispensado | Dispensado | Não se aplica
"""),
    ('VIII', 'Mineração', 'Empreendimentos | Licenciamento | Tipos do estudo | Levantamento | Monitoramento | Métodos de amostragem', r"""
MINERAÇÃO | LP, LI, LO | EIA/ RIMA | 2 Campanhas Sazonais | Pré-obra (2 campanhas com intervalos trimestrais) Instalação (campanhas com intervalos trimestrais por ano de instalação) Operação (campanhas com intervalos semestrais/4 anos) | Métodos indiretos e diretos
MINERAÇÃO | LP, LI, LO | RAP | 1 Campanha | Pré-obra (1 campanha) Instalação (2 campanhas com intervalos trimestrais por ano de instalação) Operação (2 campanhas por ano de operação/2anos) | Métodos indiretos e diretos
MINERAÇÃO | LAS | PCAS | Dispensado | Dispensado | Não se aplica
MINERAÇÃO | AA | - | Dispensado | Dispensado | Não se aplica
"""),
)

NOTAS_DOS_QUADROS = {
    'I': (
        r'\* Os empreendimentos dispensados de autorização de resgate e afugentamento, terão '
        'condicionantes específicas contempladas na Autorização de Supressão Vegetal (ASV) '
        'e/ou Autorização de Uso Alternativo de Solo (AUAS)',
    ),
    'III': (
        'LOCAL 1: é definido como a área que sofrerá interferência do empreendimento e que contemple todos os seguintes fatores:',
        'I. área antropizada;',
        'II. ausência de supressão vegetal nativa em estágio sucessional de regeneração médio ou avançado e/ou primário;',
        'III. não apresentar nenhuma interferência nos pontos que são definidos como Local 2.',
        'LOCAL 2: é definido pela interferência do empreendimento incidindo em pelo menos um dos pontos:',
        'I. necessidade de supressão de vegetação nativa em estágio sucessional de regeneração médio ou avançado e/ou primário;',
        'II. Áreas Estratégicas para Conservação da Biodiversidade.',
    ),
    'VII': (
        r'\*: As estações elevatórias de esgoto e interceptores em áreas urbanas estão dispensadas '
        'do monitoramento de fauna, exceto se os empreendimentos interceptarem áreas ecologicamente relevantes.',
    ),
}


def anexos_fauna(item):
    """Retorna as tabelas normativas para inserção na norma mãe."""
    if item['arquivo'] != 'portaria-iat-12-2024':
        raise ValueError('Os quadros pertencem à Portaria IAT 12/2024.')

    secoes = []
    for n, (romano, titulo, cabecalho, tabela) in enumerate(QUADROS, 1):
        colunas = cabecalho.split(' | ')
        secoes.extend([f'### ANEXO {romano} — {titulo} {{#anexo{n}}}', ''])
        for i, linha in enumerate(tabela.strip().splitlines(), 1):
            valores = linha.split(' | ')
            campos = ' | '.join(f'{coluna}: {valor}' for coluna, valor in zip(colunas, valores, strict=True))
            secoes.append(f'- **Anexo {romano}, Tabela 1, linha {i}** {{#anexo{n}_tab1_lin{i}}} {campos}')
        for i, nota in enumerate(NOTAS_DOS_QUADROS.get(romano, ()), 1):
            secoes.append(f'- **Anexo {romano}, nota {i}** {{#anexo{n}_lin{i}}} {nota}')
        secoes.append('')
    return '\n'.join(secoes) + '\n', {}
