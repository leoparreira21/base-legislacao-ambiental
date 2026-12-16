"""Revisão reaplicável das portarias IAT do cx-033."""
from cx_003 import bloco, modelo, pendente
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_021 import linhas_fonte
from cx_025 import remover_notas_parser
from cx_030 import caminho_publico
from cx_031 import ARQUIVOS, arquivo, membros, publicacao, quadro
from cx_033_agroindustria import NOTA_AGROINDUSTRIA, anexos_agroindustria
from cx_033_quadros import CONDICIONANTES_RARS, MUNICIPIOS_2026, OUTRAS_AREAS, QUADRO_CEUC
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iat-'
DADOS = """
371-2021;plano-manejo rppn unidade-conservacao;roteiro metodologico | plano de manejo | rppn
373-2024;licitacao;documento de oficializacao da demanda | sistemas de informacao
377-2022;defeso pesca;piracema | defeso 2022-2023 | bacias do parana e iguacu
378-2022;area-contaminada;camara tecnica | gerenciamento de areas contaminadas
381-2021;licenciamento-ambiental;termo de ajustamento de gestao | segregacao de funcoes | tce pr
381-2024;pesca;proibicao de pesca | bacias hidrograficas | estiagem
382-2022;recursos-hidricos;comissao de avaliacao de documentos | gestao hidrica
382-2024;anuencia unidade-conservacao;ilha do mel | reforma simples | areas de vila | ponta oeste
382-2026;reservatorio zoneamento;revogacao | portaria iap 230 de 2004 | portaria iat 160 de 2026
384-2021;recursos-hidricos uso-insignificante;declaracao de uso insignificante | prazo de validade | sigarh
390-2025;area-contaminada licenciamento-ambiental posto-combustivel;camara tecnica | combustiveis | pontos de abastecimento
394-2023;protecao-dados;politica de privacidade | dados pessoais | iat
396-2026;;area dos municipios | indice de participacao dos municipios | codibge
398-2021;pacuera reservatorio zoneamento;uhe tibagi montante | pacuera | zoneamento
4-2022;;contratos por prazo determinado | cres | extincao
4-2025;icms-ecologico unidade-conservacao zona-amortecimento;ceuc | areas especialmente protegidas | icms ecologico
40-2022;plano-manejo unidade-conservacao zoneamento;parque estadual do guartela | sumidouro | zona de uso intensivo
404-2025;agua-subterranea efluente impermeabilizacao lagoa-tratamento;impermeabilizacao | lagoas de tratamento | dispensa | monitoramento preventivo
407-2025;licenca-instalacao outorga-previa suspensao-licenca;suspensao | licenca de instalacao | canalizacao
"""
EMENTAS = {
    '373-2024': 'Aprova o modelo de Documento de Oficialização da Demanda para contratações de sistemas de informação finalísticos no IAT.',
    '377-2022': 'Estabelece normas de pesca para a piracema de 2022–2023 e revoga a Portaria IAT nº 345/2021.',
    '381-2024': 'Proíbe temporariamente a pesca nas bacias dos rios das Cinzas, Ivaí, Itararé, Paranapanema 4, Piquiri, Pirapó e Tibagi.',
    '382-2026': 'Revoga a Portaria IAP nº 230/2004 e a Portaria IAT nº 160/2026.',
    '390-2025': 'Designa a Câmara Técnica de apoio ao licenciamento e à fiscalização de empreendimentos de combustíveis.',
    '404-2025': 'Disciplina a impermeabilização de lagoas de tratamento e a dispensa condicionada para agroindústrias.',
}
PUBLICACOES = {
    '381-2024': ('2024-10-07', '11761', 58),
    '373-2024': ('2024-10-01', '11757', 25),
    '377-2022': ('2022-10-31', '11291', 60),
    '378-2022': ('2022-10-31', '11291', 61),
    '381-2021': ('2021-12-03', '11070', 48),
    '382-2022': ('2022-11-07', '11295', 102),
    '382-2024': ('2024-10-08', '11762', 47),
    '382-2026': ('2026-05-28', '12154', 34),
    '394-2023': ('2023-09-04', '11496', 90),
    '396-2026': ('2026-06-01', '12156', 33),
    '398-2021': ('2021-12-16', '11079', 131),
    '4-2022': ('2022-01-10', '11092', 51),
    '4-2025': ('2025-01-10', '11820', 24),
    '40-2022': ('2022-02-24', '11125', 55),
    '404-2025': ('2025-08-05', '11958', 43),
    '407-2025': ('2025-08-05', '11958', 47),
}
FONTE_GUARTELA = ARQUIVOS + '2022-03/portaria_040_2022_e_anexo.pdf'
FONTE_TAG = 'https://dioe.pr.gov.br/portal/edicoes/download/12364/'
FONTE_CEUC = ARQUIVOS + '2025-01/Portaria_04-2025_22921856-5_Anexo_unico.pdf'
GUARTELA = (
    'Item 3.1 — Quadro VII.02 — Zona de Uso Intensivo. Critérios do Zoneamento (nova redação): '
    'Presença de infra-estrutura de atendimento ao público (centro de visitantes, estradas de acesso, portal, '
    'estacionamento, áreas de descanso, lanchonete, restaurante, hospedaria, alojamento e demais estruturas de apoio, '
    'desde que de baixo impacto ambiental, submetidas a licenciamento do órgão ambiental competente, sempre '
    'priorizando formas sustentáveis de construção).',
    'Item 3.1 — Quadro VII.02 — Zona de Uso Intensivo. Usos Permitidos (nova redação): Uso público (visitação, '
    'recreação, hospedagem, alimentação e lazer mais intensivo). Educação Ambiental. Proteção.',
    'Item 3.2.1 — Figura VII.02 — Alterar a área onde atualmente estão abrangidos os panelões do sumidouro, '
    'atualmente Zona Primitiva, para Zona de Uso Intensivo.',
    'Item 3.2.4 — Zona de Uso Intensivo. Descrição (nova redação): A Zona de Uso Intensivo (figura VII 05) abriga '
    'o Centro de Visitantes, estacionamento, o alojamento do Instituto Água e Terra, a área dos “panelões” '
    'do sumidouro e a estrada do acesso ao Parque. Nessa zona serão permitidas atividades voltadas para o uso '
    'público, tais como recreação, educação ambiental, treinamento da comunidade, alimentação, hospedagem, dentre outros.',
    'Item 3.2.4 — Zona de Uso Intensivo. Normas (nova redação): Serão permitidas atividades de uso público; '
    'recreação, educação ambiental, hospedagem, alimentação, fiscalização, pesquisas e monitoramento ambiental, '
    'definidas nos respectivos subprogramas e projetos.',
    'Item 3.2.4 — Figura VII.05 — Incluir na Zona de Uso Intensivo as áreas dos “panelões” do sumidouro, '
    'atualmente Zona de Uso Primitivo, e do alojamento do Instituto Água e Terra, atualmente Zona de Uso Especial.',
    'Item 3.2.6 — Figura VII.07 — Alterar a área onde atualmente estão abrangidos os alojamentos do Instituto Água e Terra, '
    'atualmente Zona de Uso Especial, para Zona de Uso Intensivo.',
)


def quadros_ceuc():
    titulo = 'ANEXO ÚNICO — Categorias de manejo'
    a = quadro(titulo, ('Área', 'Categoria de manejo', 'Conceito técnico e legal'), QUADRO_CEUC, FONTE_CEUC)
    a = a.replace('\n\n- **Anexo 1,', '\n\n#### Quadro I {#anexo1_tab1}\n\n- **Anexo 1,', 1)
    b = quadro('Quadro II', ('Outras áreas protegidas', 'Conceito técnico e legal'), OUTRAS_AREAS)
    b = b.replace('### Quadro II {#anexo1}', '#### Quadro II {#anexo1_tab2}').replace('Tabela 1', 'Tabela 2')
    b = b.replace('anexo1_tab1_lin', 'anexo1_tab2_lin').replace(' | Conceito técnico e legal: \n', '\n')
    return a + b


def rol(s, linhas, artigo):
    ancora = f'art{artigo}_cpt'
    ini = next(i for i, l in enumerate(linhas) if l.startswith(f'Art. {artigo}'))
    fim = next(i for i, l in enumerate(linhas[ini + 1:], ini + 1)
               if l.startswith(('Art. ', 'Parágrafo único.')))
    itens = '\n'.join(f'- **Art. {artigo}º, caput, marcador {i}** {{#{ancora}_mrc{i}}} {l}'
                      for i, l in enumerate(linhas[ini + 1:fim], 1))
    padrao = rf'(?m)^([^\n]*{{#{ancora}}}) .+$'
    caput = re.sub(r'^Art\. \d+[º°]\.?(?:\s+)', '', linhas[ini])
    s, total = re.subn(padrao, lambda m: m[1] + ' ' + caput + '\n' + itens, s)
    assert total == 1
    return s


def revisar(chave, s, item, documentos):
    if chave in PUBLICACOES:
        s = publicacao(s, *PUBLICACOES[chave])
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave == '371-2021':
        from cx_033_rppn import anexo_rppn, NOTA_RPPN
        a, docs = anexo_rppn(item, linhas_fonte(item))
        documentos.update(docs)
        s = acrescentar_anexos(s, a)
        s = nota(s, NOTA_RPPN)
    elif chave in ('373-2024', '382-2024'):
        linhas = linhas_fonte(item)
        artigo = 4 if chave == '373-2024' else 15
        t = ('documento de oficialização da demanda' if chave == '373-2024'
             else 'requerimento de anuência ambiental para reforma simples')
        a = modelo(1, 'ANEXO ÚNICO', t)
        if chave == '382-2024':
            t = '#### Campo 14 — Condicionantes da anuência {#anexo1_condicionantes}'
            a += t + '\n\n' + '\n'.join(f'- **Condicionante {n}** {{#anexo1_cond{n}}} {l}'
                                            for n, l in enumerate(CONDICIONANTES_RARS.strip().splitlines(), 1)) + '\n\n'
            s = nota(s, 'O campo 14 do formulário cita normas e anexos técnicos sobre caixa d’água e cerca. O PDF vinculado traz as 15 condicionantes do formulário. Conferir os documentos técnicos complementares quando aplicáveis.')
        a += 'Formulário oficial: ' + caminho_publico(linhas[-1]) + '\n\n'
        s = separar_final(s, artigo, linhas[-4:-1], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|4 parágrafo|Ementa possivelmente truncada')
    elif chave == '377-2022':
        s = s.replace('[[decreto-estadual-6514-2008|', '[[decreto-federal-6514-2008|')
        s = nota(s, 'O art. 16 prevê efeitos a partir de 01/11/2022. Conferir o ato aplicável nos períodos posteriores ao defeso de 2022–2023.')
    elif chave == '378-2022':
        s = campo(efeito(s, 'revogado_por', []), 'situacao', 'vigente')
        linha = re.search(r'^> \*\*Ementa.*$', s, re.M)[0]
        s = trocar(s, linha, linha + '\n\n> **Vigência a conferir:** A ficha do SIA indica revogação pela '
                   '[[portaria-iat-295-2024]], que designa nova composição em 2024.')
        linhas = linhas_fonte(item)
        s = membros(membros(s, linhas, 1), linhas, 2)
        s = remover_notas_parser(s, r'18 parágrafo')
        s = nota(s, 'O SIA indica revogação pela Portaria IAT 295/2024, que designa nova composição, sem cláusula expressa de revogação. Conferir o alcance sobre as demais atribuições previstas em 2022.')
    elif chave == '381-2021':
        a = arquivo(1, 'Termo de Ajustamento de Gestão nº 21/21', FONTE_TAG + '48')
        a += arquivo(2, 'Continuação do termo e Plano de Ação', FONTE_TAG + '49')
        a += ('Síntese do instrumento: segregação entre parecer conclusivo e decisão administrativa, participação de '
              'servidor concursado, impedimento por parentesco, melhoria dos relatórios do SGA e edição dos atos de '
              'execução. Prazo geral de 30/06/2022, observados os marcos específicos do Plano de Ação.\n\n')
        s = acrescentar_anexos(s, a)
        s = nota(s, 'O endereço legado informado na ficha foi substituído pelos documentos publicados no Diário Oficial. A cláusula segunda repete o inciso I e passa de II a IV na edição consultada. A obrigação de revogar a Portaria IAP 34/2018 não é uma revogação direta por esta portaria.')
    elif chave == '381-2024':
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|Ementa possivelmente truncada')
        s = nota(s, 'Os anexos III e IV mencionados no art. 3º pertencem à Portaria IAT 219/2022. A ficha indica 04/10/2024. O ato consta do Diário Oficial de 07/10/2024.')
    elif chave == '382-2022':
        s = rol(s, linhas_fonte(item), 1)
        s = re.sub(r'(?m)(^.*\{#art1_cpt_mrc[2-6]\}.*? )[\d.]+-[\dXx](\s*)$', r'\1[suprimido]\2', s)
        s = remover_notas_parser(s, r'6 parágrafo')
        s = nota(s, 'Os números de RG foram suprimidos na base. O Diário Oficial preserva a identificação integral.')
    elif chave == '384-2021':
        s = nota(s, 'Os arts. 1º e 2º fixam 31/07/2022 como prazo para os documentos emitidos sem vencimento. O art. 3º prevê suspensão do uso até regularização.')
    elif chave == '390-2025':
        linhas = linhas_fonte(item)
        s = rol(rol(s, linhas, 1), linhas, 3)
        s = remover_notas_parser(s, r'53 parágrafo')
    elif chave == '394-2023':
        s = nota(s, 'O art. 1º situa a política no IAT. O art. 2º menciona expressamente a Controladoria-Geral do Estado no âmbito de aplicação. Conferir a divergência do original.')
    elif chave == '396-2026':
        fonte = ARQUIVOS + '2026-05/relatorio_de_calculo_de_area_dos_municipios_do_estado_do_parana_2026_0.pdf'
        planilha = ARQUIVOS + '2026-05/area_municipal_pr_2026_final.xlsx'
        s = re.sub(r'(?m)(^\*\*Art\. 1º, caput\*\* .*?) •https://.*$', r'\1', s)
        a = quadro('Relatório de Cálculo de Área dos Municípios do Paraná — 2026',
                   ('Município', 'CODFPM', 'CODIBGE', 'Área (km²)'), MUNICIPIOS_2026, fonte)
        a += 'Planilha oficial: ' + planilha + '\n\n'
        s = acrescentar_anexos(s, a)
        s = remover_notas_parser(s, r'2 parágrafo')
        s = nota(s, 'O endereço do PDF foi corrigido na transcrição. As 399 linhas foram conferidas com a planilha do IAT. O asterisco indica alteração no cálculo em relação a 2025.')
    elif chave == '398-2021':
        s = re.sub(r'(?m)(^\*\*Art\. 21, caput\*\* .*?) ANEXO I:.*$', r'\1', s)
        a = arquivo(1, 'ANEXO I — PACUERA da UHE Tibagi Montante',
                    ARQUIVOS + '2021-12/PACUERA%20UHE%20TIBAGI%20MONTANTE%20-%20REVIS%C3%83O%202021%20completo.pdf')
        a += arquivo(2, 'ANEXO II — Mapa das zonas de uso e conservação',
                     ARQUIVOS + '2021-12/ZoneamentoSocioambiental_UHETibagiMontante.pdf')
        s = acrescentar_anexos(s, a)
        s = s.replace('[[portaria-iat-69-2015|', '[[portaria-iap-69-2015|')
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|Linha do SIA com nome de arquivo')
    elif chave == '4-2025':
        s = re.sub(r'(?m)(^\*\*Art\. 26, caput\*\* .*?) DISPOSIÇÕES FINAIS\s*$', r'\1\n\n### DISPOSIÇÕES FINAIS\n', s)
        s = re.sub(r'(?m)(^\*\*Assinaturas\*\* .*?) – Anexos: https://\S+$', r'\1', s)
        s = acrescentar_anexos(s, quadros_ceuc())
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|1 parágrafo')
        s = nota(s, 'O Quadro II apresenta um conceito técnico e legal comum às quatro categorias. Nos atos revogados, conferir a continuidade de cadastros pelo regime do CEUC.')
    elif chave == '40-2022':
        s = s.replace('[[portaria-iat-217-2002|', '[[portaria-iap-217-2002|')
        s = efeito(s, 'altera', ['portaria-iap-217-2002'])
        s = acrescentar_anexos(s, bloco(1, 'ANEXO — Alteração do Encarte VII do Plano de Manejo', GUARTELA) +
                               'Arquivo oficial com as redações anteriores e novas: ' + FONTE_GUARTELA + '\n\n')
        s = nota(s, 'O art. 1º atribui a Portaria 217/2002 ao Instituto Água e Terra. A epígrafe do ato de 2002 identifica o Instituto Ambiental do Paraná. O portal do IAT também indica revisão posterior, aprovada pela Portaria IAT 542/2026.')
    elif chave == '404-2025':
        linhas = linhas_fonte(item)
        a, docs = anexos_agroindustria(item, linhas)
        documentos.update(docs)
        inicio = next(i for i, l in enumerate(linhas) if l.startswith('Link para acesso aos Anexos'))
        s = separar_final(s, 15, linhas[inicio - 2:inicio], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|3 parágrafo')
        s = nota(s, NOTA_AGROINDUSTRIA)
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
    revogacoes = {
        BASE + '345-2021': ('377-2022', 'art16'),
        'portaria-iap-230-2004': ('382-2026', 'art1'),
        BASE + '160-2026': ('382-2026', 'art1'),
        'portaria-iap-263-1998': ('4-2025', 'art29'),
        'portaria-iap-11-2012': ('4-2025', 'art29'),
        BASE + '186-2022': ('4-2025', 'art29'),
        BASE + '176-2025': ('404-2025', 'art14'),
    }
    for slug, (autor, ancora) in revogacoes.items():
        s = (pasta / (slug + '.md')).read_text()
        if BASE + autor not in s.split('revogado_por: ', 1)[1].splitlines()[0]:
            textos[slug] = revogada(s, BASE + autor, ancora, 'Revogação expressa.')
    slug = 'portaria-iap-217-2002'
    s = (pasta / (slug + '.md')).read_text()
    if BASE + '40-2022' not in s.split('alterado_por: ', 1)[1].splitlines()[0]:
        s = efeito(s, 'alterado_por', [BASE + '40-2022'])
        p = re.search(r'^> \*\*Ementa.*$', s, re.M)[0]
        textos[slug] = trocar(s, p, p + '\n\n> **Alteração:** O zoneamento do Parque Estadual do Guartelá '
                             'foi alterado pelo art. 1º e pelo [[portaria-iat-40-2022#anexo1|anexo da Portaria IAT 40/2022]].')
    slug = BASE + '348-2024'
    s = (pasta / (slug + '.md')).read_text()
    if 'Revogação expressa no Diário Oficial nº 11754' not in s:
        textos[slug] = revogada(s, BASE + '368-2024', 'art7',
                               'Revogação expressa no Diário Oficial nº 11754, p. 39.')
    descartes = {'portaria-iap-233-2009': BASE + '371-2021',
                 BASE + '368-2024': BASE + '381-2024',
                 BASE + '382-2020': BASE + '384-2021',
                 BASE + '378-2024': BASE + '390-2025',
                 BASE + '231-2020': BASE + '4-2025'}
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-033', descartes,
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
