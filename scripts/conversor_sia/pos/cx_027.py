"""Revisão reaplicável das portarias IAT do cx-027."""
from cx_003 import bloco, modelo, pendente
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_019 import historico
from cx_021 import linhas_fonte
from cx_025 import remover_notas_parser
from cx_027_pesca import NATIVAS, NAO_NATIVAS
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iat-'
DADOS = """
164-2025;unidade-conservacao;autorizacao de eventos | taxa | unidade de conservacao
166-2024;;realocacao | secretaria do turismo
167-2020;;certidao | acesso a informacao
168-2020;outorga recursos-hidricos;area critica | corrego acero | outorga
169-2020;outorga recursos-hidricos;area critica | rio ligeiro | outorga
169-2026;unidade-conservacao;drone | vant | autorizacao
176-2020;outorga recursos-hidricos;escassez hidrica | miringuava | outorga
176-2025;efluente impermeabilizacao lagoa-tratamento;impermeabilizacao | lagoas | efluentes
177-2020;pesca recursos-hidricos;pesca amadora | pesca profissional | estiagem
177-2025;pesca;pesca amadora | pesca profissional | tamanho minimo | petrechos
18-2024;app especie-exotica-invasora reserva-legal;greening | huanglongbing | supressao de exoticas
186-2022;icms-ecologico unidade-conservacao;ceuc | icms ecologico | cadastro estadual
189-2020;pesca;rio ivai | rio piquiri | pesca
189-2024;;exclusao de servidor
194-2022;turismo unidade-conservacao;edital de cadastramento | turismo de aventura | ecoturismo
195-2023;;ouvidoria | transparencia | plano de trabalho
196-2022;turismo unidade-conservacao;edital de cadastramento | condutores de visitantes
196-2023;apa mineracao unidade-conservacao;apa da escarpa devoniana | mineracao
198-2022;;transparencia | plano de trabalho
20-2022;outorga recursos-hidricos;rio sao joao | uso da agua
"""
EMENTAS = {
    '164-2025': 'Regulamenta a autorização de eventos comerciais nas unidades de conservação estaduais administradas pelo IAT.',
    '166-2024': 'Designa servidor do IAT para exercer atividades na Secretaria de Estado do Turismo em Umuarama.',
    '168-2020': 'Declara área crítica quanto ao uso dos recursos hídricos na porção hidrográfica do Córrego Acero.',
    '169-2020': 'Declara área crítica quanto ao uso dos recursos hídricos em trecho do Rio Ligeiro.',
    '169-2026': 'Disciplina o uso de aeronaves não tripuladas em unidades de conservação estaduais.',
    '18-2024': 'Dispensa autorização para supressão de exemplares exóticos nas condições de controle do greening em APP e Reserva Legal.',
    '186-2022': 'Altera dispositivos do Cadastro Estadual de Unidades de Conservação e revoga disposições da Portaria IAP nº 263/1998.',
    '189-2024': 'Exclui servidor da Portaria IAT nº 340/2023 e revoga a Portaria IAT nº 184/2024.',
    '20-2022': 'Revoga a Portaria IAT nº 61/2021 e restabelece os usos permissíveis nos trechos paranaenses do Rio São João.',
}
PUBLICACOES = {
    '166-2024': ('2024-05-14', '11659', 39),
    '169-2026': ('2026-03-10', '12102', 115),
    '176-2025': ('2025-04-09', '11881', 85),
    '177-2025': ('2025-04-09', '11881', 77),
    '18-2024': ('2024-01-11', '11576', 31),
    '186-2022': ('2022-06-03', '11190', 154),
    '195-2023': ('2023-04-17', '11400', 40),
    '196-2023': ('2023-04-24', '11404', 153),
    '20-2022': ('2022-01-27', '11105', 34),
}
MAPAS = {
    '168-2020': 'Área crítica do Córrego Acero',
    '169-2020': 'Área crítica do Rio Ligeiro',
    '176-2020': 'Área crítica de escassez hídrica do Miringuava',
}
CEUC = 'portaria-iap-263-1998'
ALTERADOR = BASE + '186-2022'
TRANSPARENCIA = 'https://www.iat.pr.gov.br/sites/agua-terra/files/documento/2023-04/PLANO_DE_TRABALHO_OUVIDORIA_IAT.pdf'


def publicacao(s, chave):
    data, edicao, pagina = PUBLICACOES[chave]
    linha = re.search(r'^data_assinatura: .*$', s, re.M)[0]
    s = re.sub(r'^data_publicacao: .*\n', '', s, flags=re.M)
    s = trocar(s, linha, linha + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"')
    return re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)


def pesca(s, linhas):
    nomes = ('Espécies nativas com captura permitida', 'Espécies não nativas com captura permitida',
             'Pescadores profissionais autorizados nos termos do art. 11, V',
             'Novos pescadores autorizados nos termos do art. 11, VI')
    periodos = ('I', 'II', 'III', 'IV')
    limites = [linhas.index('ANEXO ' + n) for n in periodos]
    a = []
    for i, (rotulo, titulo, inicio, fim) in enumerate(zip(periodos, nomes, limites, limites[1:] + [len(linhas)]), 1):
        a.extend([f'### ANEXO {rotulo} — {titulo} {{#anexo{i}}}', ''])
        if i <= 2:
            tabela, coluna = (NATIVAS, 'Comprimento total (cm)') if i == 1 else (NAO_NATIVAS, 'Origem')
            for n, (especie, popular, valor) in enumerate((l.split('|') for l in tabela.strip().splitlines()), 1):
                a.append(f'- **Anexo {rotulo}, Tabela 1, linha {n}** {{#anexo{i}_tab1_lin{n}}} '
                         f'Espécie: {especie} | Nome popular: {popular} | {coluna}: {valor}')
            if i == 1:
                a.extend(['', *(l.replace('*', r'\*', 1) for l in linhas[inicio:fim] if l.startswith('*'))])
        else:
            registros = [re.fullmatch(r'(\d{2}) (.+) (?:\d{3}\.){2}\d{3}-\d{2}', l)
                         for l in linhas[inicio:fim]]
            registros = [m for m in registros if m]
            assert [int(m[1]) for m in registros] == list(range(1, 36))
            for n, m in enumerate(registros, 1):
                a.append(f'- **Anexo {rotulo}, Tabela 1, linha {n}** {{#anexo{i}_tab1_lin{n}}} {m[2]}')
        a.extend(['', ''])
    s = separar_final(s, 20, linhas[limites[0]-2:limites[0]], '\n'.join(a))
    if re.search(r'\b\d{3}\.\d{3}\.\d{3}-\d{2}\b', s):
        raise ValueError('Identificador pessoal permaneceu após a separação dos anexos')
    s = remover_notas_parser(s, r'O texto cita anexo\(s\)|87 parágrafo|Conferência automática do parser:.*art20')
    return nota(s, 'Os Anexos I e II trazem 23 e 11 linhas. Os Anexos III e IV têm 35 pescadores cada, na ordem do Diário Oficial. A coluna de CPF só consta da publicação oficial, pp. 80–81: https://dioe.pr.gov.br/portal/edicoes/download/15750/80 e https://dioe.pr.gov.br/portal/edicoes/download/15750/81.')


def edital(s, linhas, chave):
    i = linhas.index('ANEXO ÚNICO')
    assinatura = linhas[i-2:i] if chave == '194-2022' else linhas[i-4:i-2]
    texto = [l for l in linhas[i+1:] if l != 'INSTITUTO ÁGUA E TERRA' and not l.startswith('PORTARIA Nº ')]
    paragrafos = []
    for l in texto:
        if (chave == '196-2022' and paragrafos and
                not re.match(r'^(?:\d+[.)]|[IVXL]+[.)]|[a-z]\)|EDITAL)', l)):
            paragrafos[-1] += ' ' + l
        else:
            paragrafos.append(l)
    s = separar_final(s, 2, assinatura, bloco(1, 'ANEXO ÚNICO — Edital de cadastramento', paragrafos))
    s = efeito(s, 'revoga', [])
    s = re.sub(r'^- Revoga, segundo o próprio texto: .*\n', '', s, flags=re.M)
    alvo = '29-2022' if chave == '194-2022' else '51-2022'
    s = re.sub(rf'Portaria IAT nº 0?{alvo.split("-")[0]}/ ?2022',
               lambda m: f'[[{BASE + alvo}|{m[0]}]]', s)
    s = nota(s, 'O edital aplica a portaria que disciplina o cadastramento. A cláusula de revogação no edital refere-se à autorização individual.')
    return remover_notas_parser(s, r'O texto cita anexo\(s\)|(?:47|82) parágrafo|Conferência automática do parser:.*art2')


def revisar(chave, s, item):
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in PUBLICACOES:
        s = publicacao(s, chave)
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave in MAPAS:
        s = acrescentar_anexos(s, pendente(1, 'ANEXO ÚNICO — ' + MAPAS[chave]))
    if chave == '164-2025':
        s = acrescentar_anexos(s, modelo(1, 'ANEXO I', 'solicitação para realização de evento em unidade de conservação') +
                              pendente(2, 'ANEXO II — Conteúdo pendente de conferência') +
                              modelo(3, 'ANEXO III', 'termo de reconhecimento de risco'))
        s = s.replace('[[decreto-federal-4340-2022|', '[[decreto-federal-4340-2002|')
        s = nota(s, 'A remissão ao Decreto federal 4.340 informa 2022 na ficha. O decreto que regulamenta o SNUC é de 2002. O link de anexos indicado na ficha retornou página inexistente.')
    elif chave == '169-2026':
        s = s.replace('[[decreto-estadual-4340-2002|', '[[decreto-federal-4340-2002|')
    elif chave == '177-2025':
        s = pesca(s, linhas_fonte(item))
        s = s.replace('[[decreto-estadual-6514-2008|', '[[decreto-federal-6514-2008|')
    elif chave == '186-2022':
        s = s.replace('Nova redação – Portaria IAP nº 263/1998, art. 7º', 'Nova redação do [[portaria-iap-263-1998#art7|art. 7º]]')
        s = s.replace('Nova redação – Portaria IAP nº 263/1998, art. 14', 'Nova redação do [[portaria-iap-263-1998#art14|art. 14]]')
        s = nota(s, 'A nova redação do art. 7º contém dois incisos III. A compilação conserva a numeração e usa âncoras diferentes.')
    elif chave == '189-2020':
        s = efeito(s, 'altera', [BASE + '177-2020'])
        s = nota(s, 'O art. 1º retoma a pesca nos rios Ivaí e Piquiri. A retomada dos demais rios descritos na Portaria 177/2020 não consta deste ato.')
    elif chave == '189-2024':
        s = efeito(s, 'altera', [BASE + '340-2023'])
        s = nota(s, 'O art. 2º atribui efeitos a contar de 01/05/2024.')
    elif chave in ('194-2022', '196-2022'):
        s = edital(s, linhas_fonte(item), chave)
    elif chave == '195-2023':
        a = ('### ANEXO I — Plano de Trabalho da Unidade de Ouvidoria {#anexo1}\n\n' +
             f'Plano oficial de 2023: {TRANSPARENCIA}\n\n' +
             '### ANEXO II — Plano de Trabalho da Unidade de Transparência {#anexo2}\n\n' +
             f'Plano oficial de 2023: {TRANSPARENCIA}\n\n')
        s = acrescentar_anexos(s, a)
    elif chave == '198-2022':
        s = acrescentar_anexos(s, '### ANEXO ÚNICO — Plano de Trabalho da Unidade de Transparência {#anexo1}\n\n'
                              'Plano oficial: https://www.iat.pr.gov.br/sites/agua-terra/files/documento/2022-06/PORT.%20198-2022_anexo%20unico.pdf\n\n')
    elif chave == '20-2022':
        s = nota(s, 'O art. 1º traz “Revogara Portaria” sem espaço na ficha. O Diário Oficial confirma a revogação da Portaria 61/2021.')
    return s


def nova_redacao_7(linhas):
    caput = f'**Art. 7º, caput** {{#art7_cpt}} {linhas[0].split(". ", 1)[1]} #redacao-alterada'
    itens = [caput]
    inciso = ''
    for l in linhas[1:]:
        inc = re.match(r'^(I{1,3}|IV)[.)] (.+)', l)
        if inc:
            romano = inc[1]
            id_ = ('I', 'II', 'III', 'IV').index(romano) + 1
            inciso = f'art7_cpt_inc{id_}'
            if any(f'{{#{inciso}}}' in x for x in itens):
                inciso += '-dup2'
            itens.append(f'- **Art. 7º, caput, inciso {romano}** {{#{inciso}}} {inc[2]} #redacao-alterada')
        elif (ali := re.match(r'^([a-d])\) (.+)', l)):
            itens.append(f'  - **Art. 7º, caput, alínea "{ali[1]}"** {{#{inciso}_ali{ali[1]}}} {ali[2]} #redacao-alterada')
        else:
            sub = re.fullmatch(r'c\.(\d)\) (.+)', l)
            assert sub, l
            itens.append(f'    - **Art. 7º, caput, inciso IV, alínea "c", item {sub[1]}** '
                         f'{{#art7_cpt_inc4_alic_ite{sub[1]}}} {sub[2]} #redacao-alterada')
    return '\n'.join(itens)


def compilar_ceuc(s, linhas):
    if ALTERADOR in s:
        return s
    inicio = next(i for i, l in enumerate(linhas) if l.startswith('Art. 7º.'))
    fim = next(i for i, l in enumerate(linhas) if l.startswith('Art. 2º.'))
    i14 = next(i for i, l in enumerate(linhas) if l.startswith('Art. 14.'))
    caput, par, a, b = linhas[i14:i14+4]
    t14 = (f'**Art. 14, caput** {{#art14_cpt}} {caput.removeprefix("Art. 14. ")} #redacao-alterada\n\n'
           f'**Art. 14, § 1º** {{#art14_par1}} {par.removeprefix("§ 1º. ")} #incluido\n'
           f'- **Art. 14, § 1º, alínea "a"** {{#art14_par1_alia}} {a[3:]} #incluido\n'
           f'- **Art. 14, § 1º, alínea "b"** {{#art14_par1_alib}} {b[3:]} #incluido')
    for n, art, texto in ((1, '7º', nova_redacao_7(linhas[inicio:fim])), (2, '14', t14)):
        numero = art.removesuffix('º')
        padrao = rf'(?ms)^(###### Art\. {art} \{{#art{numero}\}}).*?(?=^###)'
        s, total = re.subn(padrao, lambda m: m[1] + f'\n\nAlterações: [[{ALTERADOR}#art{n}]].\n\n' + texto + '\n\n', s)
        assert total == 1
    for art, id_ in ((15,'art15_par3'),(15,'art15_par4'),(26,'art26_cpt'),(26,'art26_par1u')):
        s, total = re.subn(rf'(?m)^(.*{{#{id_}}} ).*$', rf'\1Revogado pelo art. 3º da [[{ALTERADOR}#art3]]. #revogado', s)
        assert total == 1
    for n in (15, 26):
        t = f'###### Art. {n} {{#art{n}}}'
        s = trocar(s, t, t + f'\n\nAlterações: [[{ALTERADOR}#art3]].')
    s = efeito(s, 'alterado_por', [ALTERADOR])
    s = historico(s, ALTERADOR, 'Arts. 7º, 14, 15 e 26', 'Nova redação dos arts. 7º e 14. Revogação do art. 15, §§ 3º e 4º, e do art. 26')
    return nota(s, 'O art. 7º alterado apresenta dois incisos III no ato modificador, conservados com âncoras distintas.')


def main():
    dados = {a: (tags, termos) for a, tags, termos in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    pasta = RAIZ / 'normas'
    def ler(slug):
        return (pasta / (slug + '.md')).read_text(encoding='utf-8')

    textos = {BASE + a: revisar(a, campo(ler(BASE + a), 'tags', '[' + ', '.join(sorted(tags.split())) + ']'), fila[BASE + a])
              for a, (tags, _) in dados.items()}
    textos[CEUC] = compilar_ceuc(ler(CEUC), linhas_fonte(fila[ALTERADOR]))
    revogacoes = (
        ('164-2025', 'art27', 'portaria-iat-504-2023'),
        ('169-2026', 'art7', 'portaria-iat-86-2023'),
        ('176-2025', 'art13', 'portaria-iat-383-2023'),
        ('176-2025', 'art13', 'portaria-iat-666-2024'),
        ('177-2020', 'art6', 'portaria-iat-157-2020'),
        ('177-2025', 'art20', 'portaria-iat-219-2022'),
        ('189-2024', 'art2', 'portaria-iat-184-2024'),
        ('195-2023', 'art2', 'portaria-iat-70-2023'),
        ('196-2023', 'art1', 'portaria-iap-173-2007'),
        ('196-2023', 'art1', 'portaria-iat-116-2021'),
        ('196-2023', 'art1', 'portaria-iat-162-2021'),
        ('196-2023', 'art1', 'portaria-iat-82-2020'),
        ('20-2022', 'art1', 'portaria-iat-61-2021'),
    )
    descartes = {}
    for origem, ancora, alvo in revogacoes:
        autor = BASE + origem
        if (pasta / (alvo + '.md')).exists():
            s = ler(alvo)
            if f'[[{autor}#{ancora}]]' not in s:
                s = revogada(s, autor, ancora, 'Revogação expressa.')
            textos[alvo] = s
        else:
            descartes[alvo] = autor
    alvo = BASE + '177-2020'
    s = efeito(textos[alvo], 'alterado_por', [BASE + '189-2020'])
    s = historico(s, BASE + '189-2020', 'Rio Ivaí e Rio Piquiri', 'Restabelecimento da pesca nesses dois rios')
    textos[alvo] = re.sub(r'^texto: compilado[^\n]*\n', '', s, flags=re.M)
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-027', descartes,
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
