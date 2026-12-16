"""Revisão reaplicável das portarias IAT do cx-030."""
from cx_003 import bloco, modelo, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_021 import linhas_fonte
from cx_025 import remover_notas_parser
from cx_030_quadros import CRONOGRAMA, FRUTIFERAS, GRAMINEAS, ORNAMENTAIS
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, sia, trocar

BASE = 'portaria-iat-'
DADOS = """
253-2022;outorga recursos-hidricos;arroio jaguarandi | area critica | outorga
254-2021;outorga recursos-hidricos;rio acu | palotina | area critica
255-2023;conselho-consultivo unidade-conservacao;conselho consultivo | conselho deliberativo
255-2024;pesquisa-cientifica unidade-conservacao;pesquisa cientifica | aula pratica | unidades de conservacao
257-2023;especie-exotica-invasora silvicultura;pinus | cultivo | controle de dispersao
258-2023;especie-exotica-invasora;gramineas exoticas | pastagem | controle de dispersao
259-2021;;revogacao | portaria iat 21 de 2021
259-2023;especie-exotica-invasora;frutiferas | ornamentais | acacia mearnsii
260-2021;;revogacao | portaria iat 22 de 2021
261-2023;pacuera reservatorio zoneamento;pch bela vista | pacuera | zoneamento
262-2025;unidade-conservacao;pontos focais | patrimonio natural
263-2026;pacuera reservatorio zoneamento;uhe santa clara | pacuera | zoneamento
265-2023;apa area-urbana;apa da escarpa devoniana | energia eletrica | jaguariaiva
266-2024;app drenagem;drenagem pluvial | dissipadores | termo de compromisso
266-2026;especie-exotica-invasora silvicultura;pinus | suspensao
27-2025;divida-ativa;central gerenciadora de receitas | divida ativa
272-2022;recursos-hidricos saneamento;fema | convenios | agua no campo
273-2025;agua-subterranea area-contaminada monitoramento;monitoramento preventivo | agua subterranea | estudo hidrogeologico
"""
EMENTAS = {
    '253-2022': 'Declara área crítica quanto ao uso de recursos hídricos na porção hidrográfica do Arroio Jaguarandi.',
    '255-2024': 'Disciplina as autorizações para pesquisas científicas e aulas práticas nas unidades de conservação do Paraná.',
    '257-2023': 'Estabelece procedimentos para o cultivo e o controle de dispersão de Pinus no Paraná.',
    '258-2023': 'Estabelece condições de uso e controle de gramíneas exóticas invasoras da categoria II.',
    '262-2025': 'Revoga as Portarias IAT nº 270/2024, 271/2024 e 290/2024.',
    '272-2022': 'Aprova critérios de seleção de municípios para convênios com recursos do Fundo Estadual do Meio Ambiente.',
    '273-2025': 'Disciplina o monitoramento preventivo de águas subterrâneas em áreas com atividades potencialmente geradoras de contaminação.',
}
PUBLICACOES = {
    '253-2022': ('2022-08-03','11231',78),
    '254-2021': ('2021-08-16','10999',84),
    '255-2023': ('2023-05-24','11425',17),
    '255-2024': ('2024-07-11','11699',40),
    '257-2023': ('2023-05-24','11425',14),
    '258-2023': ('2023-05-24','11425',15),
    '259-2021': ('2021-08-18','11001',83),
    '259-2023': ('2023-05-24','11425',16),
    '260-2021': ('2021-08-18','11001',83),
    '261-2023': ('2023-05-26','11427',59),
    '262-2025': ('2025-05-16','11903',146),
    '263-2026': ('2026-04-08','12121',27),
    '265-2023': ('2023-05-26','11427',59),
    '266-2024': ('2024-07-19','11705',35),
    '266-2026': ('2026-04-08','12121',30),
    '27-2025': ('2025-01-22','11828',57),
    '272-2022': ('2022-08-15','11239',65),
    '273-2025': ('2025-05-20','11905',170),
}
MAPAS = {'253-2022': 'Área crítica do Arroio Jaguarandi', '254-2021': 'Área crítica do Rio Açu'}
REVOGADOS_PONTOS = ('270-2024', '271-2024', '290-2024')


def publicacao(s, chave):
    data, edicao, pagina = PUBLICACOES[chave]
    linha = re.search(r'^data_assinatura: .*$', s, re.M)[0]
    s = re.sub(r'^data_publicacao: .*\n', '', s, flags=re.M)
    s = trocar(s, linha, linha + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"')
    return re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)


def caminho_publico(linha):
    return re.search(r'https://\S+', linha)[0].replace('/arquivos_restritos/files/', '/files/')


def anexos_pacuera(linhas):
    entradas = [(linhas[i-1], caminho_publico(l)) for i, l in enumerate(linhas)
                if '/arquivos_restritos/files/' in l and linhas[i-1].lower().startswith('anexo')]
    assert len(entradas) in (4, 5)
    return ''.join(f'### {titulo} {{#anexo{i}}}\n\nArquivo oficial: {url}\n\n'
                   for i, (titulo, url) in enumerate(entradas, 1))


def tabela_especies(numero, titulo, registros):
    saida = [f'### {titulo} {{#anexo{numero}}}', '']
    for i, (especie, popular) in enumerate((l.split('|') for l in registros.strip().splitlines()), 1):
        saida.append(f'- **Anexo {numero}, Tabela 1, linha {i}** {{#anexo{numero}_tab1_lin{i}}} '
                     f'Nome científico: {especie} | Nome popular: {popular}')
    return '\n'.join(saida) + '\n\n'


def cronograma():
    saida = ['### ANEXO ÚNICO — Cronograma de implementação da Central Gerenciadora de Receitas {#anexo1}', '']
    for i, (ano, atividade, meses) in enumerate((l.split('|') for l in CRONOGRAMA.strip().splitlines()), 1):
        saida.append(f'- **Anexo Único, Tabela 1, linha {i}** {{#anexo1_tab1_lin{i}}} '
                     f'Exercício: {ano} | Atividade: {atividade} | Meses assinalados: {meses}')
    return '\n'.join(saida) + '\n\n'


def revisar(chave, s, item, documentos):
    s = publicacao(s, chave)
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in MAPAS:
        s = acrescentar_anexos(s, pendente(1, 'ANEXO ÚNICO — ' + MAPAS[chave]))
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave == '255-2023':
        s = s.replace('[[decreto-estadual-2519-1998|', '[[decreto-federal-2519-1998|')
        s = s.replace('[[decreto-estadual-5758-2006|', '[[decreto-federal-5758-2006|')
        s = acrescentar_anexos(s, pendente(1, 'ANEXO I — Modelo de edital de chamamento para o conselho'))
        s = nota(s, 'Os arts. 10 e 11 revogam genericamente composições e regimentos anteriores. Conferir o alcance e a retificação pela Portaria IAT 519/2023.')
    elif chave == '255-2024':
        linhas = linhas_fonte(item)
        i = next(i for i,l in enumerate(linhas) if l.startswith('Acesse os anexos'))
        a = ''.join(modelo(n, f'ANEXO {n}', t) for n, t in enumerate((
            'requerimento de autorização de pesquisa científica', 'termo de compromisso',
            'pedido de renovação de autorização de pesquisa', 'requerimento de autorização de aula prática',
            'termo de compromisso para aula prática', 'termo de assunção de riscos'), 1))
        s = separar_final(s, 18, linhas[i-2:i], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|3 parágrafo')
        s = nota(s, 'Modelos oficiais: ' + caminho_publico(linhas[i]))
    elif chave == '257-2023':
        autor = BASE + '266-2026'
        s = efeito(s, 'alterado_por', [autor])
        p = re.search(r'^> \*\*Ementa.*$', s, re.M)[0]
        s = trocar(s, p, p + f'\n\n> **Vigência:** Suspensa pelo art. 1º da [[{autor}#art1]] até a finalização do processo de revisão previsto na Portaria IAT nº 265/2026.')
    elif chave == '258-2023':
        a = tabela_especies(1, 'ANEXO — Gramíneas enquadradas na categoria II da Portaria IAP 59/2015', GRAMINEAS)
        s = separar_assinatura(s, 'GRAMÍNEAS ENQUADRADAS', a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)')
        s = nota(s, 'A tabela de sete espécies continua nas páginas 15 e 16 da edição nº 11425 do Diário Oficial.')
    elif chave == '259-2023':
        a = (tabela_especies(1, 'ANEXO 1 — Espécies exóticas invasoras frutíferas', FRUTIFERAS) +
             tabela_especies(2, 'ANEXO 2 — Espécies exóticas invasoras ornamentais e sombreamento', ORNAMENTAIS))
        s = separar_assinatura(s, 'ANEXO 1', a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)')
    elif chave == '261-2023':
        linhas = linhas_fonte(item)
        s = re.sub(r'(?m)(^\*\*Art\. 18, caput\*\* .*?) Anexo I -.*$', r'\1', s)
        s = acrescentar_anexos(s, anexos_pacuera(linhas))
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|Linha do SIA com nome de arquivo')
        s = nota(s, 'Os cinco planos, mapas e arquivos georreferenciados foram identificados e vinculados ao caminho público atual do IAT.')
    elif chave == '263-2026':
        linhas = linhas_fonte(item)
        i = next(i for i,l in enumerate(linhas) if l.startswith('ANEXO I - PACUERA'))
        s = separar_final(s, 17, linhas[i-3:i-1], anexos_pacuera(linhas))
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|Linha do SIA com nome de arquivo')
        s = nota(s, 'O art. 16 enumera três anexos; a publicação do IAT traz um quarto arquivo, relativo à zona de autossalvamento do PAE.')
    elif chave == '266-2024':
        linhas = linhas_fonte(item)
        a = (modelo(1, 'ANEXO ÚNICO', 'termo de compromisso de recuperação ambiental') +
             'Modelo oficial editável: ' + caminho_publico(linhas[-1]) + '\n\n')
        s = separar_final(s, 16, linhas[-4:-2], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|3 parágrafo')
    elif chave == '266-2026':
        s = efeito(s, 'altera', [BASE + '257-2023'])
    elif chave == '27-2025':
        linhas = linhas_fonte(item)
        s = re.sub(r'(?m)(^\*\*Assinaturas\*\*.*?) – https://\S+\s*$', r'\1', s)
        s = acrescentar_anexos(s, cronograma())
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)')
        s = nota(s, 'O cronograma do Anexo Único tem 13 atividades. Para cada uma, foram transcritos os meses marcados no PDF oficial: ' + caminho_publico(linhas[-1]))
    elif chave == '272-2022':
        linhas = linhas_fonte(item)
        inicio = linhas.index('ANEXO ÚNICO')
        a = bloco(1, 'ANEXO ÚNICO — Critérios de seleção para convênios', linhas[inicio+1:])
        s = separar_final(s, 2, linhas[inicio-4:inicio-2], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|37 parágrafo|Conferência automática do parser:.*art2')
    elif chave == '273-2025':
        from cx_030_monitoramento import anexos_monitoramento, NOTA_MONITORAMENTO
        linhas = linhas_fonte(item)
        inicio = next(i for i,l in enumerate(linhas) if l.startswith('LINK PARA ACESSAR OS ANEXOS'))
        a, docs = anexos_monitoramento(item, linhas)
        documentos.update(docs)
        s = separar_final(s, 10, linhas[inicio-2:inicio], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|71 parágrafo|Conferência automática do parser:.*art10')
        s = nota(s, NOTA_MONITORAMENTO)
    return s


def main():
    dados = {a: (tags, termos) for a, tags, termos in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    pasta = RAIZ / 'normas'
    documentos, textos = {}, {}
    for a, (tags, _) in dados.items():
        slug = BASE + a
        s = campo((pasta / (slug+'.md')).read_text(), 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
        textos[slug] = revisar(a, s, fila[slug], documentos)
    for slug, s in documentos.items():
        (pasta / 'anexos' / (slug + '.md')).write_text(s, encoding='utf-8')

    descartes = {BASE + a: BASE + b for a, b in (
        ('83-2024', '255-2024'), ('21-2021', '259-2021'), ('22-2021', '260-2021'),
        ('70-2024', '266-2024'), *((a, '262-2025') for a in REVOGADOS_PONTOS))}
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-030', descartes,
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
