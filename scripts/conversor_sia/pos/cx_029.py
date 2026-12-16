"""Revisão reaplicável das portarias IAT do cx-029."""
from cx_003 import modelo, pendente
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_021 import linhas_fonte, listas
from cx_025 import remover_notas_parser
from lote_sema import RAIZ, campo, consolidar, editorial, nota, re, revogada, sia, trocar

BASE = 'portaria-iat-'
DADOS = """
23-2023;sicar;cadastro ambiental rural | cancelamento de car
23-2025;unidade-conservacao;fiscalizacao de contrato | parques parana
230-2022;outorga recursos-hidricos;rio isolina | area critica | outorga
231-2024;cavidade-natural;camara tecnica de cavernas | ctcave
232-2022;;compliance | plano de trabalho anual
232-2024;agrotoxico logistica-reversa;embalagem vazia de agrotoxico | devolucao
234-2022;;revogacao | iat 99 de 2020 | iat 356 de 2020
236-2022;;revogacao | iat 229 de 2022
238-2024;;afastamento eleitoral
239-2021;autorizacao-ambiental;autorizacao direta | atividades nao sujeitas a licenciamento
239-2023;licenciamento-ambiental posto-combustivel;camara tecnica de combustiveis | sistemas retalhistas
241-2021;produto-florestal-nao-madeireiro;produto florestal nao madeireiro | manejo | pfnm
242-2020;outorga recursos-hidricos;corrego tres angicos | area critica | capanema
242-2021;pesca;rio das cinzas | proibicao de pesca | estoque de pescado
243-2020;outorga recursos-hidricos;rio vinte e tres | area critica | outorga
244-2020;outorga recursos-hidricos;rio passa dois | area critica | lapa
244-2021;conversao-multa multa;conversao de multa ambiental | adesao
244-2023;fauna unidade-conservacao;passarinhar parana | observacao de aves
248-2021;outorga recursos-hidricos;rio da divisa | area critica | outorga
250-2023;agrotoxico logistica-reversa;embalagem vazia de agrotoxico | saco de resgate
"""
EMENTAS = {
    '23-2025': 'Designa responsáveis pela fiscalização do contrato de gestão do Projeto VRS — Parques Paraná.',
    '230-2022': 'Declara área crítica quanto ao uso de recursos hídricos na porção hidrográfica do Rio Isolina.',
    '231-2024': 'Altera a composição da Câmara Técnica de Cavernas e revoga a Portaria IAT nº 22/2023.',
    '232-2024': 'Disciplina a devolução, a vistoria e o registro das embalagens de agrotóxicos e afins.',
    '236-2022': 'Revoga a Portaria IAT nº 229/2022.',
    '239-2023': 'Institui a composição e as atribuições da Câmara Técnica de Combustíveis.',
    '242-2020': 'Declara área crítica quanto ao uso de recursos hídricos na porção hidrográfica do Córrego Três Angicos.',
    '243-2020': 'Declara área crítica quanto ao uso de recursos hídricos na porção hidrográfica do Rio Vinte e Três.',
    '244-2020': 'Declara área crítica quanto ao uso de recursos hídricos na porção hidrográfica do Rio Passa Dois.',
    '244-2023': 'Regulamenta a observação de aves em unidades de conservação estaduais no âmbito do Projeto Passarinhar Paraná.',
}
PUBLICACOES = {
    '23-2023': ('2023-01-27','11348',27),
    '23-2025': ('2025-01-21','11827',22),
    '230-2022': ('2022-07-20','11221',53),
    '231-2024': ('2024-07-01','11691',40),
    '232-2022': ('2022-07-20','11221',54),
    '232-2024': ('2024-07-02','11692',59),
    '234-2022': ('2022-07-21','11222',90),
    '236-2022': ('2022-07-22','11223',56),
    '238-2024': ('2024-07-04','11694',68),
    '239-2021': ('2021-07-26','10984',75),
    '239-2023': ('2023-05-11','11416',52),
    '241-2021': ('2021-07-29','10987',41),
    '242-2020': ('2020-08-20','10754',70),
    '242-2021': ('2021-07-29','10987',43),
    '243-2020': ('2020-08-20','10754',71),
    '244-2020': ('2020-08-20','10754',71),
    '244-2021': ('2021-08-03','10990',81),
    '244-2023': ('2023-05-18','11421',58),
    '248-2021': ('2021-08-09','10994',90),
    '250-2023': ('2023-05-22','11423',35),
}
MAPAS = {
    '230-2022': 'Área crítica do Rio Isolina',
    '242-2020': 'Área crítica do Córrego Três Angicos',
    '243-2020': 'Área crítica do Rio Vinte e Três',
    '244-2020': 'Área crítica do Rio Passa Dois',
    '248-2021': 'Área crítica do Rio da Divisa',
}
COMPLIANCE = 'https://www.iat.pr.gov.br/sites/agua-terra/files/documento/2022-07/PLANODETRABALHOCOMPLIANCEIAT.pdf'
EMBALAGENS = ('https://www.iat.pr.gov.br/sites/agua-terra/files/documento/2024-07/'
              'Portaria_232-2024_20178225-2-Entrega-de-embalagens-de-agrotoxicos_ANEXOS.pdf')


def publicacao(s, chave):
    data, edicao, pagina = PUBLICACOES[chave]
    linha = re.search(r'^data_assinatura: .*$', s, re.M)[0]
    s = re.sub(r'^data_publicacao: .*\n', '', s, flags=re.M)
    s = trocar(s, linha, linha + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"')
    return re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)


def membros(s, linhas, artigo, fim):
    inicio = next(i for i,l in enumerate(linhas) if l.startswith(f'Art. {artigo}'))
    fim = next(i for i,l in enumerate(linhas) if l.startswith(f'Art. {fim}'))
    partes = []
    for l in linhas[inicio:fim]:
        if l.startswith(('-', '–', '•')):
            partes.append(l.lstrip('-–• ').strip())
        elif partes:
            partes[-1] += ' ' + l
    assert partes
    ancora = f'art{artigo}_cpt'
    padrao = rf'(?m)^(\*\*Art\. {artigo}º, caput\*\* {{#{ancora}}} .*?:).*'
    s, total = re.subn(padrao, lambda m: m[1] + ''.join(
        f'\n- **Art. {artigo}º, caput, marcador {i}** {{#{ancora}_mrc{i}}} {t}'
        for i, t in enumerate(partes, 1)), s)
    assert total == 1
    return s


def revisar(chave, s, item, documentos):
    s = publicacao(s, chave)
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in MAPAS:
        s = acrescentar_anexos(s, pendente(1, 'ANEXO ÚNICO — ' + MAPAS[chave]))
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave == '23-2023':
        s = re.sub(r'(?m)^(\*\*Art\. 2º, caput\*\* \{#art2_cpt\} .*?:) (A\) .*)$',
                   lambda m: m[1] + ''.join(f'\n- **Art. 2º, caput, marcador {i}** {{#art2_cpt_mrc{i}}} {l}'
                                        for i, l in enumerate(re.split(r' (?=[B-D]\) )', m[2]), 1)), s)
    elif chave == '231-2024':
        s = membros(s, linhas_fonte(item), 1, 2)
        s = remover_notas_parser(s, r'9 parágrafo')
    elif chave == '232-2022':
        s = re.sub(r'https://www\.iat\.pr\.gov\.br/[^\n]*?PLANODETRABALHOCOMPLIANCEIAT\.pdf', COMPLIANCE, s)
        s = acrescentar_anexos(s, f'### Plano de Trabalho Anual do Agente de Compliance {{#anexo1}}\n\nPlano oficial de 2022: {COMPLIANCE}\n\n')
    elif chave == '232-2024':
        linhas = linhas_fonte(item)
        a = (modelo(1, 'ANEXO 1', 'recibo de devolução de embalagens vazias de agrotóxicos') +
             modelo(2, 'ANEXO 2', 'declaração de ciência de irregularidade e discriminação de embalagens laváveis não lavadas'))
        s = separar_final(s, 6, linhas[-3:-1], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|3 parágrafo')
        s = nota(s, 'A ficha interrompe o endereço de anexos antes da extensão do arquivo. Modelos conferidos no PDF oficial: ' + EMBALAGENS)
    elif chave == '234-2022':
        s = trocar(s, 'Portarias IAT nº 099, de 17 de março de 2020 e nº 356, de 29 de outubro de 2020',
                   'Portarias IAT nº [[portaria-iat-99-2020|099, de 17 de março de 2020]] e nº [[portaria-iat-356-2020|356, de 29 de outubro de 2020]]')
    elif chave == '239-2021':
        linhas = linhas_fonte(item)
        inicio = linhas.index('ANEXO I')
        a = (modelo(1, 'ANEXO I', 'requerimento de autorização direta de pessoa física ou jurídica') +
             modelo(2, 'ANEXO II', 'cronograma de atividades'))
        s = separar_final(s, 10, linhas[inicio-4:inicio-2], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|35 parágrafo')
    elif chave == '241-2021':
        from cx_029_pfnm import NOTA_TRANSCRICAO_PFNM, anexo_pfnm
        linhas = linhas_fonte(item)
        inicio = linhas.index('ANEXO 1')
        a, docs = anexo_pfnm(item, linhas)
        documentos.update(docs)
        s = separar_final(s, 20, linhas[inicio-4:inicio-2], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|6 parágrafo')
        s = nota(s, NOTA_TRANSCRICAO_PFNM)
        for num, ano in ((4339, 2002), (4703, 2003), (5051, 2004)):
            s = s.replace(f'[[decreto-estadual-{num}-{ano}|', f'[[decreto-federal-{num}-{ano}|')
    elif chave == '244-2021':
        s = s.replace('[[decreto-estadual-3179-1999|', '[[decreto-federal-3179-1999|')
    elif chave == '244-2023':
        linhas = linhas_fonte(item)
        inicio = linhas.index('ANEXO I')
        a = (modelo(1, 'ANEXO I', 'cadastro de observador de aves') +
             modelo(2, 'ANEXO II', 'declaração de conhecimento de risco e termo de responsabilidade'))
        s = separar_final(s, 19, linhas[inicio-2:inicio], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|40 parágrafo')
        s = nota(s, 'O art. 18 indica “180 (cento e vinte) dias” para elaborar o Manual Operacional. A divergência entre o número e o texto foi preservada para conferência.')
    elif chave == '248-2021':
        s = re.sub(r' Portaria IAT nº 248/2021 Fl\. 02\.', '', s)
    elif chave == '250-2023':
        s = listas(s, 'art3_cpt', 'Art. 3º, caput', ' • ')
        s = remover_notas_parser(s, r'3 parágrafo')
    return s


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

    alvo, autor = 'portaria-iap-119-2016', BASE + '23-2023'
    s = ler(alvo)
    if f'[[{autor}#art10]]' not in s:
        s = revogada(s, autor, 'art10', 'Revogação expressa.')
    textos[alvo] = s
    descartes = {BASE + a: BASE + b for a, b in (
        ('22-2023', '231-2024'), ('99-2020', '234-2022'), ('356-2020', '234-2022'),
        ('229-2022', '236-2022'), ('383-2021', '239-2023'), ('314-2022', '239-2023'))}
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-029', descartes,
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
