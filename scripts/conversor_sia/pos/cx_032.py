"""Revisão reaplicável das portarias IAT do cx-032."""
from cx_003 import modelo, pendente
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_021 import linhas_fonte, listas
from cx_025 import remover_notas_parser
from cx_030 import caminho_publico
from cx_031 import ARQUIVOS, publicacao, quadro
from cx_032_municipios import MUNICIPIOS_2024
from lote_sema import RAIZ, campo, consolidar, editorial, nota, re, revogada, sia, trocar

BASE = 'portaria-iat-'
DADOS = """
312-2021;efluente outorga recursos-hidricos;corrego gaviao | area critica | toledo | nova santa rosa
319-2024;;area dos municipios | indice de participacao dos municipios | codibge
321-2023;outorga recursos-hidricos;rio ligeiro | lajeado passo das pedras | enquadramento transitorio
323-2026;pesca recursos-hidricos;represa do capivari | acidente ambiental | proibicao temporaria
328-2022;licitacao;manual de procedimentos administrativos | contratacao | convenios
332-2021;conversao-multa fiscalizacao multa;conversao de multa | hipossuficiencia economica
338-2024;cana-de-acucar queima-controlada;queima controlada | despalha | suspensao
339-2025;unidade-conservacao;drones | vant | protecao integral
344-2023;biodiversidade restauracao-ecologica vegetacao-nativa;plataforma aecr | remanescentes florestais
345-2021;defeso pesca;defeso 2021-2022 | bacia do rio parana | rio iguacu
347-2024;compensacao-ambiental licenciamento-ambiental;grau de impacto | matriz de valoracao | compensacao ambiental
348-2024;pesca;proibicao da pesca | rio das cinzas | ivai | piquiri | tibagi
349-2022;;processo administrativo disciplinar | anulacao
350-2022;autorizacao-ambiental suspensao-licenca;suspensao de autorizacao ambiental | paranagua
354-2021;outorga recursos-hidricos;rio azul | coeficiente c | outorga
354-2025;;revogacao | portaria iat 130 de 2024
360-2024;dano-ambiental incendio-florestal restauracao-ecologica;incendio florestal | prad | reparacao de dano
363-2024;;verificacao preliminar | frota | veiculos inserviveis
367-2023;apa plano-manejo unidade-conservacao;serra da esperanca | ogm | plano de manejo
"""
EMENTAS = {
    '321-2023': 'Estabelece o enquadramento transitório para fins de outorga de trechos do Rio Ligeiro e do Lajeado Passo das Pedras.',
    '339-2025': 'Disciplina o uso de drones nas unidades de conservação de proteção integral administradas pelo IAT.',
    '345-2021': 'Estabelece normas de pesca para o defeso de 2021–2022 nas bacias dos rios Paraná e Iguaçu no Paraná.',
    '348-2024': 'Estabelece proibição temporária de pesca nas bacias dos rios das Cinzas, Ivaí, Piquiri e Tibagi.',
    '350-2022': 'Suspende a Autorização Ambiental nº 57952, na área de atuação do Escritório Regional de Paranaguá.',
    '354-2025': 'Revoga a Portaria IAT nº 130/2024.',
}
PUBLICACOES = {
    '312-2021': ('2021-10-08', '11035', 69),
    '319-2024': ('2024-08-29', '11734', 53),
    '321-2023': ('2023-07-07', '11455', 65),
    '323-2026': ('2026-05-06', '12138', 24),
    '328-2022': ('2022-09-28', '11269', 243),
    '332-2021': ('2021-10-25', '11044', 221),
    '338-2024': ('2024-09-09', '11741', 76),
    '339-2025': ('2025-06-24', '11928', 97),
    '344-2023': ('2023-07-27', '11469', 16),
    '345-2021': ('2021-11-11', '11055', 116),
    '348-2024': ('2024-09-12', '11744', 33),
    '349-2022': ('2022-10-06', '11275', 144),
    '350-2022': ('2022-10-07', '11276', 107),
    '354-2025': ('2025-07-03', '11935', 66),
    '360-2024': ('2024-09-19', '11749', 36),
    '363-2024': ('2024-09-25', '11753', 45),
    '367-2023': ('2023-08-17', '11484', 24),
}


def marcadores_matriz(s, linhas):
    ancoras = ('art1_cpt', 'art2_cpt', 'art3_cpt', 'art4_cpt', 'art5_cpt',
               'art6_cpt', 'art6-dup2_cpt', 'art7_cpt', 'art8_cpt')
    posicoes = [i for i, l in enumerate(linhas) if re.match(r'^Art\. \d', l)]
    assert len(posicoes) == len(ancoras)
    for n in (0, 2, 3, 5, 6, 7):
        i, fim = posicoes[n], posicoes[n + 1]
        ancora = ancoras[n]
        titulo = 'Art. ' + ('6º' if n == 6 else ancora.split('_')[0][3:] + 'º')
        caput = re.sub(r'^Art\. \d+[º°]\.\s+', '', linhas[i])
        registros = linhas[i + 1:fim]
        if ancora == 'art7_cpt':
            registros = [registros[0] + ' ' + registros[1], registros[2]]
        registros = [l.replace(' <= ', ' ≤ ') for l in registros]
        itens = '\n'.join(f'- **{titulo}, quadro, linha {numero}** {{#{ancora}_qdr_lin{numero}}} {l}'
                          for numero, l in enumerate(registros, 1))
        padrao = rf'(?m)^([^\n]*{{#{ancora}}}) .*(?:\n- \*\*[^\n]*{{#{ancora}_inc[^\n]*)*'
        s, ocorrencias = re.subn(padrao, lambda m: m[1] + ' ' + caput + '\n' + itens, s)
        assert ocorrencias == 1
    s = remover_notas_parser(s, r'41 parágrafo|Conferência automática do parser: ID duplicado: art6;')
    return nota(s, 'A ficha traz dois arts. 6º. A numeração repetida foi preservada e o segundo recebeu o ID art6-dup2. No art. 7º, “localização (V)” diverge da designação “natureza dos impactos”, dada pelo art. 2º, V.')


def revisar(chave, s, item):
    if chave in PUBLICACOES:
        s = publicacao(s, *PUBLICACOES[chave])
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in ('332-2021', '345-2021'):
        s = s.replace('[[decreto-estadual-6514-2008|', '[[decreto-federal-6514-2008|')
    if chave == '312-2021':
        s = acrescentar_anexos(s, pendente(1, 'ANEXO ÚNICO — Mapa da área crítica do Córrego Gavião'))
    elif chave == '319-2024':
        fonte = ARQUIVOS + '2024-08/relatorio_calculo_de_area_municipios_pr_2024.pdf'
        s = re.sub(r'https://\S+/relatorio_calculo_de_area_municipios_pr_2024\.pdf', fonte, s)
        a = quadro('Relatório de Cálculo de Área dos Municípios do Paraná — 2024',
                   ('Município', 'CODFPM', 'CODIBGE', 'Área (km²)'), MUNICIPIOS_2024, fonte)
        s = acrescentar_anexos(s, a)
        s = nota(s, 'O asterisco indica alteração no cálculo da área em relação a 2023, conforme a legenda do relatório. A base reproduz as 399 linhas de dados.')
    elif chave == '323-2026':
        s = nota(s, 'O art. 4º estabelece vigência inicial de 30 dias da publicação. A fila do SIA identifica a Portaria IAT 406/2026 como ato de prorrogação por 40 dias. Conferir os demais atos sobre a área antes de aplicar a restrição.')
    elif chave == '328-2022':
        s = acrescentar_anexos(s, pendente(1, 'Manual de Procedimentos Administrativos — 1ª versão'))
    elif chave == '332-2021':
        s = s.replace('[[decreto-estadual-9179-2017|', '[[decreto-federal-9179-2017|')
        s = nota(s, 'Conferir a aplicação do regime de conversão de multa perante a legislação posterior e o valor de referência do art. 7º.')
    elif chave == '338-2024':
        s = nota(s, 'O SIA apresenta 07/09/2024 como data de publicação. O ato consta do Diário Oficial nº 11741 de 09/09/2024, p. 76. O art. 1º prevê suspensão por período mínimo de 90 dias.')
    elif chave == '339-2025':
        linhas = linhas_fonte(item)
        i = linhas.index('ANEXO I')
        a = modelo(1, 'ANEXO I', 'solicitação de uso de VANT em unidades de conservação')
        s = separar_final(s, 8, linhas[i-2:i], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|22 parágrafo|Conferência automática do parser:.*art8')
        s = nota(s, 'O art. 7º revoga expressamente a Portaria IAT 86/2023. A Portaria IAT 169/2026 voltou a citar a 86/2023 na cláusula de revogação. Conferir eventual substituição tácita da Portaria 339/2025.')
    elif chave == '344-2023':
        s = nota(s, 'Revogação indicada no campo de observações do SIA pela Portaria IAT 151/2024.')
    elif chave == '345-2021':
        s = nota(s, 'O art. 1º usa “anualmente” e explicita somente o intervalo de 01/11/2021 a 28/02/2022. O art. 16 dá efeitos desde 01/11/2021. Conferir a edição aplicável para os demais períodos.')
    elif chave == '347-2024':
        s = marcadores_matriz(s, linhas_fonte(item))
    elif chave == '348-2024':
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)')
        s = nota(s, 'Os anexos III e IV citados no art. 3º integram a Portaria IAT 219/2022. A Portaria IAT 368/2024 é indicada como revogadora na ficha do SIA.')
    elif chave == '349-2022':
        s = re.sub(r'(?m)(^\*\*Art\. 2º, caput\*\* .+)$',
                   lambda m: re.sub(r' (Presidente:|Membro\s*:)', r'\n- \1', m[1]), s)
        s = re.sub(r'(RG n[º°.]+ )[\d.]+-\d', r'\1[suprimido]', s)
        s = remover_notas_parser(s, r'3 parágrafo')
        s = nota(s, 'Os números de RG foram suprimidos na base. A fonte oficial preserva a identificação integral.')
    elif chave == '350-2022':
        s = re.sub(r'(CPF n[º°.]+ )[\d.]+-\d', r'\1[suprimido]', s)
        s = nota(s, 'O número de CPF foi suprimido na base. A fonte oficial preserva a identificação integral.')
    elif chave == '360-2024':
        s = nota(s, 'O art. 7º vincula a vigência ao prazo do Decreto Estadual nº 7.258/2024. Conferir a sua duração e prorrogações.')
    elif chave == '363-2024':
        s = listas(s, 'art2_cpt', 'Art. 2º, caput', ' - ')
        s = remover_notas_parser(s, r'2 parágrafo')
    elif chave == '367-2023':
        s = nota(s, 'A autorização prévia do órgão gestor passa a ser exigida para o plantio de OGM no interior da APA da Serra da Esperança. A cláusula de revogação é genérica. Conferir a redação correspondente no plano de manejo.')
    return s


def main():
    dados = {a: (tags, termos) for a, tags, termos in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    pasta = RAIZ / 'normas'
    textos = {}
    for a, (tags, _) in dados.items():
        slug = BASE + a
        s = campo((pasta / (slug + '.md')).read_text(), 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
        textos[slug] = revisar(a, s, fila[slug])
    antigo = BASE + '86-2023'
    autor = BASE + '339-2025'
    s = (pasta / (antigo + '.md')).read_text()
    if autor not in s.split('revogado_por: ', 1)[1].splitlines()[0]:
        s = revogada(s, autor, 'art7', 'Revogação expressa anterior à da Portaria IAT 169/2026.')
        textos[antigo] = nota(s, 'O art. 7º da [[portaria-iat-339-2025#art7|Portaria IAT 339/2025]] já havia revogado este ato quando a Portaria IAT 169/2026 repetiu a revogação.')
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-032',
               {BASE + '329-2024': BASE + '338-2024', BASE + '130-2024': BASE + '354-2025'},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
