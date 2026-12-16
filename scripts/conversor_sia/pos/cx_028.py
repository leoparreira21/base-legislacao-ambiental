"""Revisão reaplicável das portarias IAT do cx-028."""
from cx_003 import modelo, pendente
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_019 import historico
from cx_021 import linhas_fonte
from cx_025 import remover_notas_parser
from cx_028_pesca import NATIVAS, NAO_NATIVAS
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iat-'
DADOS = """
200-2020;pesca;pesca continental | rios paranaenses | estiagem
200-2023;licenciamento-ambiental;asfalto novo vida nova | dispensa de licenciamento
203-2020;pacuera reservatorio zoneamento;salto caxias | pacuera | zoneamento
203-2022;fauna;reconhecimento de animais silvestres | especialistas
204-2022;icms-ecologico manancial;uso da terra | manancial | indice de qualidade ambiental
204-2024;;realocacao | secretaria do turismo
205-2021;semente viveiro;programa voluntariado | viveiro | laboratorio de sementes
205-2025;processo-administrativo;verificacao preliminar | licenciamento ambiental
207-2025;auditoria processo-administrativo;comissao de auditoria
208-2021;oleo-lubrificante residuo-perigoso;oleo lubrificante usado ou contaminado | oluc
213-2020;outorga recursos-hidricos;area critica | outorga
217-2022;licenciamento-ambiental queima-controlada;cana de acucar | queima controlada
221-2020;queima-controlada;cana de acucar | queima controlada | despalha
222-2023;;centro interativo de informacao e memoria
223-2025;pesca;pesca amadora | pesca profissional | tamanho minimo | petrechos
225-2020;fiscalizacao queima-controlada;queima controlada | autos de infracao
225-2022;;afastamento eleitoral
226-2022;outorga recursos-hidricos;manual tecnico de outorgas | concessao
229-2021;outorga recursos-hidricos;rio pioneiro | area critica | outorga
23-2020;semente unidade-conservacao;coleta de sementes | sementes florestais nativas
"""
EMENTAS = {
    '200-2023': 'Disciplina exigências ambientais para atividades do programa Asfalto Novo, Vida Nova.',
    '204-2022': 'Inclui critérios de uso e cobertura da terra no cálculo do índice de qualidade ambiental de mananciais.',
    '204-2024': 'Designa servidora do IAT para exercer atividades na Secretaria de Estado do Turismo.',
    '205-2025': 'Institui verificação preliminar de indícios de irregularidades em processo de licenciamento ambiental.',
    '213-2020': 'Declara área crítica quanto ao uso de recursos hídricos e estabelece critérios temporários de outorga.',
    '217-2022': 'Inclui regra decorrente de decisão judicial no licenciamento de queimadas controladas de cana-de-açúcar.',
    '222-2023': 'Disciplina a constituição do Centro Interativo de Informação e Memória do IAT.',
    '225-2020': 'Altera a vigência da suspensão da queima controlada da cana-de-açúcar e disciplina o cancelamento de autos de infração.',
    '226-2022': 'Altera o prazo máximo de outorga de direito de uso de recursos hídricos para concessionárias de serviços públicos.',
}
PUBLICACOES = {
    '200-2023': ('2023-04-25', '11405', 28),
    '204-2024': ('2024-06-12', '11678', 66),
    '205-2021': ('2021-06-29', '10965', 43),
    '205-2025': ('2025-04-14', '11884', 31),
    '207-2025': ('2025-04-14', '11884', 31),
    '208-2021': ('2021-07-06', '10970', 102),
    '213-2020': ('2020-07-24', '10735', 155),
    '217-2022': ('2022-07-08', '11213', 106),
    '221-2020': ('2020-08-06', '10744', 59),
    '222-2023': ('2023-05-10', '11415', 48),
    '223-2025': ('2025-04-30', '11893', 205),
    '225-2020': ('2020-08-12', '10748', 46),
    '225-2022': ('2022-07-14', '11217', 56),
    '226-2022': ('2022-07-18', '11219', 44),
}
ALTERACOES = {
    '203-2020': 'portaria-iap-71-2018',
    '204-2022': 'portaria-suderhsa-44-1996',
    '217-2022': 'portaria-iat-43-2022',
    '226-2022': 'portaria-iat-125-2022',
}


def publicacao(s, chave):
    data, edicao, pagina = PUBLICACOES[chave]
    linha = re.search(r'^data_assinatura: .*$', s, re.M)[0]
    s = re.sub(r'^data_publicacao: .*\n', '', s, flags=re.M)
    s = trocar(s, linha, linha + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"')
    return re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)


def caxias(s, linhas):
    inicios = [next(i for i, l in enumerate(linhas) if re.match(rf'^Art\. {n}[°º]\. ', l)) for n in range(2, 8)]
    alvos = ('arts. 4º, 5º, 6º, 7º e 9º', 'art. 10', 'art. 11', 'art. 12', 'art. 25')
    saida = []
    for n, (ini, fim, alvo) in enumerate(zip(inicios, inicios[1:], alvos), 2):
        comando = re.sub(r'^Art\. \d+[º°]\. ', '', linhas[ini])
        saida.extend([f'###### Art. {n}º {{#art{n}}}', '',
                      f'**Art. {n}º, caput** {{#art{n}_cpt}} {comando}', '',
                      f'> **Alteração da [[portaria-iap-71-2018]], {alvo}** {{#art{n}_cpt_alt1}}',
                      *('> ' + l for l in linhas[ini+1:fim]), ''])
    s, total = re.subn(r'(?ms)^###### Art\. 2º \{#art2\}.*?(?=^###### Art\. 7º \{#art7\}\n\n\*\*Art\. 7º, caput\*\* \{#art7_cpt\} Esta Portaria)',
                      lambda _: '\n'.join(saida) + '\n', s)
    if total == 0:
        i = s.index('###### Art. 2º {#art2}')
        j = s.rindex('###### Art. 7º')
        s = s[:i] + '\n'.join(saida) + '\n' + s[j:]
        s = s.replace('art7-dup2}', 'art7}').replace('art7-dup2_cpt}', 'art7_cpt}')
    return nota(remover_notas_parser(s, r'18 parágrafo|Conferência automática do parser:'), 'Os arts. 2º a 6º transcrevem dispositivos da Portaria IAP 71/2018. A ficha apresenta datas divergentes para o ato alterado: 04/04/2018 no considerando e 04/02/2018 no art. 1º.')


def qualidade(s, linhas):
    inicio = next(i for i,l in enumerate(linhas) if l.startswith('Parágrafo único.'))
    fim = next(i for i,l in enumerate(linhas) if l.startswith('Art. 2º.'))
    p = linhas[inicio].removeprefix('Parágrafo único. ')
    a = ['> **Parágrafo único acrescentado ao art. 1º da [[portaria-suderhsa-44-1996]]** {#art1_cpt_alt1}', f'> {p}', '',
         'Tabela de classes de uso da terra e pesos (sem título numérico no original).', '']
    for i, l in enumerate(linhas[inicio+2:fim], 1):
        classe, area, peso = l.split(' / ')
        a.append(f'- **Art. 1º, Tabela 1, linha {i}** {{#art1_tab1_lin{i}}} Classe: {classe} | Área (%): {area} | Peso: {peso}')
    s, total = re.subn(r'(?ms)^\*\*Art\. 1º, parágrafo único\*\* .*?(?=^###### Art\. 2º)', lambda _: '\n'.join(a) + '\n\n', s)
    assert total == 1
    return remover_notas_parser(s, r'16 parágrafo')


def voluntarios(s, linhas):
    i = linhas.index('ANEXO I')
    a = ''.join(modelo(n, f'ANEXO {n}', t) for n, t in enumerate((
        'formulário de cadastro de voluntário', 'termo de adesão ao programa',
        'plano de trabalho individual', 'relatório de voluntariado'), 1))
    s = separar_final(s, 15, linhas[i-4:i-2], a)
    return remover_notas_parser(s, r'O texto cita anexo\(s\)|256 parágrafo|Conferência automática do parser:.*art15')


def pesca(s, linhas):
    nomes = ('Espécies nativas com captura permitida', 'Espécies não nativas com captura permitida',
             'Pescadores profissionais autorizados nos termos do art. 11, V',
             'Novos pescadores autorizados nos termos do art. 11, VI')
    romanos = ('I', 'II', 'III', 'IV')
    limites = [linhas.index('ANEXO ' + n) for n in romanos]
    a = []
    for i, (romano, titulo, inicio, fim) in enumerate(zip(romanos, nomes, limites, limites[1:] + [len(linhas)]), 1):
        a.extend([f'### ANEXO {romano} — {titulo} {{#anexo{i}}}', ''])
        if i <= 2:
            tabela, coluna = (NATIVAS, 'Comprimento total (cm)') if i == 1 else (NAO_NATIVAS, 'Origem')
            for n, (especie, nome, valor) in enumerate((l.split('|') for l in tabela.strip().splitlines()), 1):
                a.append(f'- **Anexo {romano}, Tabela 1, linha {n}** {{#anexo{i}_tab1_lin{n}}} '
                         f'Espécie: {especie} | Nome popular: {nome} | {coluna}: {valor}')
            if i == 1:
                a.extend(['', *(l.replace('*', r'\*', 1).replace('fo-cinho', 'focinho') for l in linhas[inicio:fim] if l.startswith('*'))])
        else:
            registros = [re.fullmatch(r'(\d{2}) (.+) (\d{3}\.\*{3}\.\*{3}-\d{2})', l.strip())
                         for l in linhas[inicio:fim]]
            registros = [m for m in registros if m]
            assert [int(m[1]) for m in registros] == list(range(1, 36))
            for n, m in enumerate(registros, 1):
                cpf = m[3].replace('*', r'\*')
                a.append(f'- **Anexo {romano}, Tabela 1, linha {n}** {{#anexo{i}_tab1_lin{n}}} Nome: {m[2]} | CPF: {cpf}')
        a.extend(['', ''])
    s = separar_final(s, 20, linhas[limites[0]-2:limites[0]], '\n'.join(a))
    s = remover_notas_parser(s, r'O texto cita anexo\(s\)|85 parágrafo|Conferência automática do parser:.*art20')
    return nota(s, 'As páginas 208 e 209 do Diário Oficial contêm os quatro anexos. A edição abrevia os nomes e mascara os CPFs dos Anexos III e IV. Foram mantidas as abreviações e as máscaras da publicação.')


def revisar(chave, s, item):
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in PUBLICACOES:
        s = publicacao(s, chave)
    if chave in ALTERACOES:
        s = efeito(s, 'altera', [ALTERACOES[chave]])
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave == '200-2020':
        s = efeito(s, 'altera', [BASE + '177-2020'])
        s = nota(s, 'Os rios reabertos à pesca aparecem no art. 1º. A revogação expressa recai sobre a Portaria 189/2020. O art. 3º faz a vigência contar de 03/07/2020.')
    elif chave == '203-2020':
        s = caxias(s, linhas_fonte(item))
    elif chave == '204-2022':
        s = qualidade(s, linhas_fonte(item))
    elif chave == '205-2021':
        s = voluntarios(s, linhas_fonte(item))
    elif chave == '207-2025':
        s = efeito(s, 'alterado_por', [BASE + '527-2025'])
        s = nota(s, 'A ficha indica prorrogação pela Portaria IAT 527/2025. Conferir prazo e publicação do ato prorrogador.')
    elif chave in ('213-2020', '229-2021'):
        s = acrescentar_anexos(s, pendente(1, 'ANEXO ÚNICO — Mapa da área crítica de uso de recursos hídricos'))
    elif chave == '217-2022':
        s = re.sub(r'(?m)^\*\*Art\. 1º, parágrafo único\*\* \{#art1_par1u\} (.*)$',
                   r'> **Parágrafo único acrescentado ao art. 1º da [[portaria-iat-43-2022]]** {#art1_cpt_alt1}\n> \1', s)
    elif chave == '223-2025':
        s = pesca(s, linhas_fonte(item))
        s = s.replace('[[decreto-estadual-6514-2008|', '[[decreto-federal-6514-2008|')
    elif chave == '225-2020':
        s = nota(s, 'O art. 1º dá nova redação à cláusula de vigência da Portaria 221/2020 e o art. 3º diz revogá-la. O Diário Oficial confirma ambas as fórmulas e as datas de 10 e 17 de agosto.')
    elif chave == '226-2022':
        s = re.sub(r'(?m)(^\*\*Art\. 1º, caput\*\* .*?seguinte redação:) (.*)$',
                   r'\1\n\n> **Nova redação do [[portaria-iat-125-2022#art3|art. 3º]]** {#art1_cpt_alt1}\n> \2', s)
    elif chave == '23-2020':
        s = acrescentar_anexos(s, pendente(1, 'ANEXO I — Formulário de solicitação de coleta de sementes'))
        s = nota(s, 'O SIA traz dois arts. 8º. A numeração foi mantida com âncoras distintas.')
    return s


def atualizar_221(s, linhas):
    autor = BASE + '225-2020'
    if autor in s:
        return s
    texto = next(l.split('3º. ', 1)[1].rstrip('”') for l in linhas if l.startswith('“Art.3º.'))
    s = re.sub(r'(?m)^(.*\{#art3_cpt\} ).*$', lambda m: m[1] + texto + ' #redacao-alterada', s)
    s = trocar(s, '###### Art. 3º {#art3}', f'###### Art. 3º {{#art3}}\n\nAlterações: [[{autor}#art1]] e [[{autor}#art3]].')
    s = efeito(s, 'alterado_por', [autor])
    s = nota(s, 'O art. 3º da Portaria 225/2020 prevê a revogação deste dispositivo e seu art. 1º dá nova redação a ele. A redação foi exibida para conferência com a publicação.')
    return historico(s, autor, 'Art. 3º', 'Nova data de vigência. A cláusula de revogação do ato alterador ficou sinalizada.')


def atualizar_125(s, linhas):
    autor = BASE + '226-2022'
    if autor in s:
        return s
    l = next(l for l in linhas if 'passa a ter seguinte redação:' in l)
    texto = l.split('passa a ter seguinte redação: ', 1)[1].rstrip('”')
    s = re.sub(r'(?m)^(.*\{#art3_cpt\} ).*$', lambda m: m[1] + texto + ' #redacao-alterada', s)
    s = trocar(s, '###### Art. 3º {#art3}', f'###### Art. 3º {{#art3}}\n\nAlterações: [[{autor}#art1]].')
    s = efeito(s, 'alterado_por', [autor])
    s = re.sub(r'^texto: .*\n', '', s, flags=re.M)
    s = nota(s, 'A Portaria 226/2022 foi posteriormente revogada segundo o cadastro do SIA. Conferir a Portaria 560/2025 para determinar os efeitos sobre o manual.')
    return historico(s, autor, 'Art. 3º', 'Prazo máximo da outorga vinculado ao contrato de concessão')


def main():
    dados = {a: (tags, termos) for a, tags, termos in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    pasta = RAIZ / 'normas'
    def ler(slug):
        return (pasta / (slug + '.md')).read_text(encoding='utf-8')

    textos = {BASE + a: revisar(a, campo(ler(BASE + a), 'tags', '[' + ', '.join(sorted(tags.split())) + ']'), fila[BASE + a])
              for a, (tags, _) in dados.items()}
    textos[BASE + '221-2020'] = atualizar_221(textos[BASE + '221-2020'], linhas_fonte(fila[BASE + '225-2020']))
    textos[BASE + '125-2022'] = atualizar_125(ler(BASE + '125-2022'), linhas_fonte(fila[BASE + '226-2022']))
    for a, b, ancora in (('189-2020', '200-2020', 'art3'), ('177-2025', '223-2025', 'art20')):
        s = ler(BASE + a)
        if f'[[{BASE + b}#{ancora}]]' not in s:
            s = revogada(s, BASE + b, ancora, 'Revogação expressa.')
        textos[BASE + a] = s
    alvo = BASE + '177-2020'
    s = ler(alvo)
    if BASE + '200-2020' not in s:
        s = efeito(s, 'alterado_por', [BASE + '189-2020', BASE + '200-2020'])
        s = re.sub(r'(?m)^(\| \[\[portaria-iat-189-2020#art1\]\].*\|)$',
                   r'\1\n| [[portaria-iat-200-2020#art1]] | Nove rios do Paraná | Restabelecimento da pesca nos rios listados |', s)
    textos[alvo] = s
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-028', incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
