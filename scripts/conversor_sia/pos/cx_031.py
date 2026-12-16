"""Revisão reaplicável das portarias IAT do cx-031."""
from cx_003 import bloco, modelo, pendente
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_021 import linhas_fonte
from cx_025 import remover_notas_parser
from cx_030 import caminho_publico
from cx_031_quadros import MUNICIPIOS, UNIDADES
from cx_031_uas import NOTA_UAS, anexos_uas
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iat-'
IAT = 'https://www.iat.pr.gov.br'
ARQUIVOS = IAT + '/sites/agua-terra/files/documento/'
ESTUDOS = IAT + '/Pagina/Estudos-Ambientais-0'
DADOS = """
273-2026;auto-infracao fiscalizacao recursos-hidricos;agua controlada | autos de infracao | advertencia
278-2022;pacuera reservatorio zoneamento;uhe baixo iguacu | pacuera | zoneamento
28-2025;unidade-conservacao;investe parques | doacao | retificacao
284-2023;outorga recursos-hidricos;manual tecnico de outorgas | cancelamento tecnico | termo de responsabilidade
286-2023;pacuera reservatorio zoneamento;uhe governador parigot de souza | pacuera | zoneamento
286-2024;condicionante outorga recursos-hidricos;sigarh | envio de condicionantes | prazos
29-2022;turismo unidade-conservacao;ecoturismo | turismo de aventura | autorizacao de empresas
29-2025;;gestao patrimonial | inventario de imoveis | plano de acao
290-2025;agua-subterranea area-contaminada outorga recursos-hidricos;engenheiro beltrao | area critica | agua subterranea
291-2025;restauracao-ecologica vegetacao-nativa;doacao de mudas | sementes | tubetes | termo de contrapartida
294-2021;fiscalizacao;manual de fiscalizacao ambiental | versao 2021
295-2024;area-contaminada;camara tecnica | gerenciamento de areas contaminadas
297-2022;regularizacao-fundiaria;imovel campo alto | acao discriminatoria administrativa
297-2023;inventario-florestal supressao-vegetacao uso-alternativo-solo;uso alternativo do solo | estagio inicial | estagio medio
298-2022;regularizacao-fundiaria;gleba javacaem | acao discriminatoria administrativa
298-2023;aterro-sanitario eia-rima residuo-solido-urbano;operacao percola | ampliacao de aterro | eia rima
299-2022;regularizacao-fundiaria;imovel poco grande | acao discriminatoria administrativa
299-2025;;area dos municipios | indice de participacao dos municipios | codibge
308-2026;autorizacao-ambiental residuo-solido;camara tecnica de residuos | autorizacao ambiental
31-2022;efluente outorga recursos-hidricos;tres barras do parana | area critica | corrego sem nome
"""
EMENTAS = {
    '273-2026': 'Disciplina a conversão em advertência de autos de infração lavrados na operação Água Controlada.',
    '278-2022': 'Aprova o PACUERA da Usina Hidrelétrica Baixo Iguaçu e disciplina o uso do entorno do reservatório.',
    '28-2025': 'Retifica os Anexos I, II e III da Portaria IAT nº 615/2024, relativos ao programa Investe Parques.',
    '286-2023': 'Aprova o PACUERA da Usina Hidrelétrica Governador Parigot de Souza e disciplina o uso do entorno do reservatório.',
    '29-2025': 'Aprova o cronograma do Plano de Ação para procedimentos contábeis patrimoniais no IAT.',
    '290-2025': 'Declara área crítica quanto ao uso de águas subterrâneas em Engenheiro Beltrão.',
    '295-2024': 'Designa os integrantes e o apoio técnico da Câmara Técnica de Gerenciamento de Áreas Contaminadas.',
}
PUBLICACOES = {
    '273-2026': ('2026-04-10', '12123', 61),
    '28-2025': ('2025-01-22', '11828', 58),
    '284-2023': ('2023-06-12', '11436', 45),
    '286-2023': ('2023-06-13', '11437', 41),
    '286-2024': ('2024-07-30', '11712', 27),
    '29-2022': ('2022-02-17', '11120', 88),
    '29-2025': ('2025-01-22', '11828', 58),
    '290-2025': ('2025-05-26', '11909', 45),
    '291-2025': ('2025-05-26', '11909', 40),
    '295-2024': ('2024-08-05', '11716', 74),
    '297-2022': ('2022-08-31', '11251', 99),
    '298-2022': ('2022-08-31', '11251', 99),
    '298-2023': ('2023-06-28', '11448', 21),
    '299-2022': ('2022-08-31', '11251', 99),
    '299-2025': ('2025-05-29', '11912', 48),
    '308-2026': ('2026-04-27', '12132', 42),
}
MUDAS = """
Regularização de imóveis rurais — APP|2.000|1.000|50
Regularização de imóveis rurais — Reserva Legal|2.000|1.000|50
Regularização de imóveis rurais — APP e Reserva Legal|2.000|1.000|50
Recomposição de unidade de conservação|3.000|1.000|x
Eventos|300|100|25
Reflorestamento|2.000|500|x
Projetos de pesquisa|1.000|500|x
Projetos de pesquisa apoiados pelo IAT|3.000|1.000|x
Licenciamento ambiental|2.000|1.000|x
Enriquecimento florestal|1.000|1.000|50
Auto de infração|2.000|1.000|x
Plantio voluntário|300|100|x
"""
PATRIMONIO = """
Inventário de bens imóveis|06/01/2025|31/01/2026|Responsáveis designados nas unidades vinculadas às diretorias e escritórios regionais
Regularização cartorial de bens imóveis|10/01/2025|14/10/2026|DIAFI/DAG/PATRIMÔNIO, DIGET/GEGE
Cessão de uso de bens imóveis|08/01/2025|05/10/2026|DIAFI/DAG/PATRIMÔNIO, DIPAN/GEAP, responsáveis das unidades e escritórios regionais, Departamento de Patrimônio do Estado (SEAP/DPE)
Mapas, plantas, croquis e georreferenciamento|07/01/2025|02/10/2026|DIAFI/DAG/PATRIMÔNIO, DIGET/GEGE, DIPAN/GEAP
Valoração de bens imóveis|09/01/2025|06/10/2026|DIAFI, DIAFI/DAG/PATRIMÔNIO, DIGET, DIPAN/GEAP, GEFI, GEFI/CONTABILIDADE
"""


def publicacao(s, data, edicao, pagina):
    linha = re.search(r'^data_assinatura: .*$', s, re.M)[0]
    s = re.sub(r'^data_publicacao: .*\n', '', s, flags=re.M)
    s = trocar(s, linha, linha + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"')
    return re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)


def quadro(titulo, campos, dados, fonte=''):
    saida = [f'### {titulo} {{#anexo1}}', '']
    if fonte:
        saida.extend(['Arquivo oficial: ' + fonte, ''])
    for i, linha in enumerate(dados.strip().splitlines(), 1):
        celulas = ' | '.join(f'{chave}: {valor}'
                             for chave, valor in zip(campos, linha.split('|'), strict=True))
        saida.append(f'- **Anexo 1, Tabela 1, linha {i}** {{#anexo1_tab1_lin{i}}} {celulas}')
    return '\n'.join(saida) + '\n\n'


def arquivo(n, titulo, url):
    return f'### {titulo} {{#anexo{n}}}\n\nArquivo oficial: {url}\n\n'


def pacuera(chave, s, linhas):
    if chave == '278-2022':
        anexos = ''.join(arquivo(n, titulo, ARQUIVOS + '2022-08/' + caminho)
                         for n, (titulo, caminho) in enumerate((
                             ('ANEXO I — PACUERA Baixo Iguaçu', 'Anexo_2_PACUERABaixoiguacu.pdf'),
                             ('ANEXO II — Mapa das zonas de uso e conservação', 'Anexo_3_MapadoZoneamento.pdf'),
                             ('ANEXO III — Mapeamento georreferenciado', 'Anexo_4_Shapes.rar')), 1))
        artigo = 22
    else:
        registros = [(linhas[i - 1], caminho_publico(l)) for i, l in enumerate(linhas)
                     if '/arquivos_restritos/files/' in l]
        assert len(registros) == 5
        anexos = ''.join(arquivo(n, t, u) for n, (t, u) in enumerate(registros, 1))
        anexos += pendente(6, 'ANEXO VI — Mapeamento georreferenciado', 'Página indicada pelo ato: ' + ESTUDOS)
        anexos += pendente(7, 'ANEXO VII — Documento citado no art. 17')
        artigo = 17
        s = nota(s, 'O art. 5º, III, traz duas alíneas “a” consecutivas, conforme a ficha.')
        s = nota(s, 'O art. 17 enumera sete anexos. O SIA lista apenas I a VI e o portal do IAT não apresenta arquivo para o shapefile do Anexo VI.')
    s = re.sub(rf'(?m)(^\*\*Art\. {artigo}, caput\*\* .*?) Anexo I [–-].*$', r'\1', s)
    s = acrescentar_anexos(s, anexos)
    return remover_notas_parser(s, r'O texto cita anexo\(s\)|Linha do SIA com nome de arquivo')


def membros(s, linhas, artigo):
    inicio = next(i for i, l in enumerate(linhas) if l.startswith(f'Art. {artigo}'))
    fim = next(i for i, l in enumerate(linhas) if l.startswith(f'Art. {artigo + 1}'))
    lista = linhas[inicio + 1:fim]
    assert all(l.startswith('- ') for l in lista)
    alvos = '\n'.join(f'- **Art. {artigo}º, caput, marcador {n}** {{#art{artigo}_cpt_mrc{n}}} {l[2:]}'
                      for n, l in enumerate(lista, 1))
    padrao = rf'(?m)(^\*\*Art\. {artigo}º, caput\*\* .*?:) - .+$'
    s, n = re.subn(padrao, lambda m: m[1] + '\n' + alvos, s)
    assert n == 1
    return s


def revisar(chave, s, item, documentos):
    if chave in PUBLICACOES:
        s = publicacao(s, *PUBLICACOES[chave])
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave in ('273-2026', '29-2022'):
        s = s.replace('[[decreto-estadual-6514-2008|', '[[decreto-federal-6514-2008|')
    if chave in ('278-2022', '286-2023'):
        s = pacuera(chave, s, linhas_fonte(item))
    elif chave == '28-2025':
        s = efeito(s, 'altera', [BASE + '615-2024'])
        a = bloco(1, 'ANEXO I — Relação de unidades de conservação', UNIDADES.strip().splitlines())
        a += modelo(2, 'ANEXO II', 'termo de apoio')
        a += modelo(3, 'ANEXO III', 'plano de trabalho')
        s = acrescentar_anexos(s, a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)')
        s = nota(s, 'Anexos oficiais: ' + ARQUIVOS + '2025-01/Portaria_28-2025_Anexos.pdf')
    elif chave == '284-2023':
        linhas = linhas_fonte(item)
        i = linhas.index('ANEXO I')
        j = next(i for i, l in enumerate(linhas) if l.startswith('MODELO DE ATO'))
        a = bloco(1, 'ANEXO I — Suspensão e revogação de outorgas', linhas[i + 1:j])
        a += 'Modelos de ato de suspensão total por prazo determinado e por prazo indeterminado.\n\n'
        a += modelo(2, 'ANEXO II', 'termo de responsabilidade do técnico')
        s = separar_final(s, 5, linhas[i - 4:i - 2], a)
        s = remover_notas_parser(s, r'56 parágrafo|Anexo com artigos|Conferência automática do parser: ID duplicado: art1;')
        s = nota(s, 'O art. 1º determina o acréscimo do item “Revogação/Cancelamento Técnico”. O Anexo I da ficha apresenta a seção 1.3 e dois modelos de suspensão total, sem item autônomo com esse título. Conferir o inteiro teor publicado.')
    elif chave == '29-2022':
        linhas = linhas_fonte(item)
        i = linhas.index('ANEXO I')
        a = ''.join(modelo(n, f'ANEXO {romano}', t) for n, (romano, t) in enumerate((
            ('I', 'requerimento de autorização de pessoa jurídica'), ('II', 'termo de reconhecimento de risco'),
            ('III', 'declaração de atuação regular'), ('IV', 'autorização'),
            ('V', 'edital de cadastramento'), ('VI', 'advertência, suspensão ou cassação')), 1))
        s = separar_final(s, 24, linhas[i - 4:i - 2], a)
        s = s.replace('[[lei-federal-1-2008|', '[[lei-federal-11771-2008|')
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|188 parágrafo|Conferência automática do parser:.*art24')
        s = nota(s, 'No art. 10, a numeração original salta do inciso XXIII ao XXV.')
        s = nota(s, 'O quinto considerando traz “Lei Federal nº 11.77/2008”. O link aponta para a Lei nº 11.771/2008, regulamentada pelo Decreto nº 7.381/2010. A revogação pela Portaria IAT 430/2024 consta na ficha do SIA.')
    elif chave == '29-2025':
        fonte = ARQUIVOS + '2025-01/Portaria_29-2025_Anexo.pdf'
        s = re.sub(r'https://\S+/Portaria_29-2025_Anexo\.pdf', fonte, s)
        a = quadro('Anexo ao art. 1º — Cronograma do Plano de Ação',
                   ('Ação', 'Início', 'Conclusão', 'Responsáveis pelo envio de informações'), PATRIMONIO, fonte)
        s = acrescentar_anexos(s, a)
        s = nota(s, 'O caput do art. 1º menciona bens móveis. Os incisos e o cronograma oficial tratam de bens imóveis. O quadro da base reúne as cinco ações, os prazos e os responsáveis. O PDF contém as observações operacionais.')
    elif chave == '290-2025':
        linhas = linhas_fonte(item)
        a = arquivo(1, 'ANEXO ÚNICO — Mapa da área crítica em Engenheiro Beltrão', caminho_publico(linhas[-1]))
        s = separar_final(s, 5, linhas[-3:-1], a)
        s = re.sub(r'(?m)(^\*\*Art\. 1º, caput\*\* .+)$',
                   lambda m: re.sub(r' - (Ponto \d:)', r'\n- \1', m[0]), s)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|7 parágrafo')
    elif chave == '291-2025':
        linhas = linhas_fonte(item)
        i = linhas.index('ANEXO I')
        dados = '\n'.join(l.replace('|', '|Coordenador|', 1) for l in MUDAS.strip().splitlines())
        a = quadro('ANEXO I — Quantidades máximas de mudas por beneficiário, imóvel e ano',
                   ('Finalidade', 'Responsável', '115 cc', '280 cc', '3,6 L'), dados)
        a += modelo(2, 'ANEXO II', 'termo de contrapartida')
        a += modelo(3, 'ANEXO III', 'termo de recebimento de insumos, materiais e equipamentos por contrapartida')
        s = separar_final(s, 37, linhas[i - 4:i - 2], a)
        s = s.replace('[[lei-federal-12651-2021|', '[[lei-federal-12651-2012|')
        s = s.replace('[[lei-estadual-14230-2021|', '[[lei-federal-14230-2021|')
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|Conferência automática do parser:.*art37')
        s = nota(s, 'O art. 24 remete ao Anexo III para o Termo de Contrapartida, cujo modelo é o Anexo II. O preâmbulo indica 2021 para a Lei Federal nº 12.651, que é de 2012. Grafias preservadas na transcrição.')
        s = nota(s, 'O trecho que começa com “Nos casos de requerentes” no art. 24 está sem numeração na ficha. Conferir se corresponde a novo inciso.')
    elif chave == '294-2021':
        s = acrescentar_anexos(s, pendente(1, 'Manual de Fiscalização Ambiental — versão 2021'))
        s = nota(s, 'Conferir a substituição material da versão de 2011, aprovada pela Portaria IAP nº 246/2011, e as alterações posteriores na versão de 2021.')
    elif chave == '295-2024':
        linhas = linhas_fonte(item)
        s = membros(membros(s, linhas, 1), linhas, 2)
        s = remover_notas_parser(s, r'48 parágrafo')
    elif chave == '297-2023':
        linhas = linhas_fonte(item)
        a, docs = anexos_uas(item, linhas)
        documentos.update(docs)
        s = separar_final(s, 19, linhas[-4:-2], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|3 parágrafo|Conferência automática do parser:.*art19')
        s = nota(s, NOTA_UAS)
    elif chave == '298-2023':
        s = acrescentar_anexos(s, pendente(1, 'Termo de Referência — EIA/RIMA para ampliação de aterros sanitários'))
    elif chave == '299-2025':
        linhas = linhas_fonte(item)
        fonte = next(caminho_publico(l) for l in linhas if '/arquivos_restritos/files/' in l)
        a = quadro('Relatório de Cálculo de Área dos Municípios do Paraná — 2025',
                   ('Município', 'CODFPM', 'CODIBGE', 'Área (km²)'), MUNICIPIOS, fonte)
        s = acrescentar_anexos(s, a)
        s = nota(s, 'O asterisco indica município com alteração de área no comparativo 2024–2025, conforme a legenda do relatório. A base reproduz as 399 linhas de dados.')
    elif chave == '308-2026':
        s = membros(s, linhas_fonte(item), 3)
        s = remover_notas_parser(s, r'11 parágrafo')
    elif chave == '31-2022':
        s = acrescentar_anexos(s, pendente(1, 'ANEXO ÚNICO — Mapa da área crítica em Três Barras do Paraná'))
    return s


def main():
    dados = {a: (tags, termos) for a, tags, termos in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    pasta = RAIZ / 'normas'
    documentos, textos = {}, {}
    for a, (tags, _) in dados.items():
        slug = BASE + a
        s = campo((pasta / (slug + '.md')).read_text(), 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
        textos[slug] = revisar(a, s, fila[slug], documentos)
    for slug, s in documentos.items():
        (pasta / 'anexos' / (slug + '.md')).write_text(s, encoding='utf-8')
    revogada_slug = BASE + '386-2020'
    revogador = BASE + '291-2025'
    s = (pasta / (revogada_slug + '.md')).read_text()
    textos[revogada_slug] = s if revogador in s.split('revogado_por: ', 1)[1].splitlines()[0] else (
        revogada(s, revogador, 'art37', 'Revogação expressa.'))
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-031',
               {BASE + '399-2024': BASE + '308-2026'}, incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
