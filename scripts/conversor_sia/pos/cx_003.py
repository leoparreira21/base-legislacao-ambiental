"""Revisão do cx-003. Reaplicar após sia.py, usando o mesmo SIA_CACHE."""
import csv
import json
import re
import urllib.request
from pathlib import Path

from cx_001 import RAIZ, CONSULTAS, sia, campo, ler, nota, trocar
from cx_002 import artigos_finais, inserir_anexo
from cx_003_clima import matrizes

DADOS = """
iap-97-2014;reserva-legal sicar licenciamento-ambiental;reserva legal | cadastro ambiental rural | sicar
iat-104-2024;autorizacao-florestal supressao-vegetacao uso-alternativo-solo;uso alternativo do solo | uas | supressao de vegetacao nativa
iat-20-2021;compensacao impacto-ambiental unidade-conservacao;compensacao ambiental | grau de impacto ambiental | unidade de protecao integral
iat-250-2020;compensacao unidade-conservacao;camara de compensacao ambiental | compensacao ambiental
iat-28-2023;fauna autorizacao-ambiental licenciamento-ambiental;estudo de fauna | resgate de fauna | monitoramento de fauna | levantamento de fauna
iat-29-2023;fauna impacto-ambiental estudo-ambiental;grie | gdap | estudo de fauna | matriz de impacto a fauna
iat-300-2022;autorizacao-florestal supressao-vegetacao flora;supressao de vegetacao | asv | resgate de flora | inventario de vegetacao
iat-331-2021;autorizacao-florestal lenha sinaflor;aproveitamento de material lenhoso | lenha | sinaflor | documento de origem florestal
iat-37-2022;licenciamento-municipal licenciamento-ambiental;licenciamento municipal | impacto ambiental local | certificado ambiental
iat-386-2020;restauracao-ecologica viveiro semente;doacao de mudas | viveiro florestal | reflor | parana mais verde
iat-404-2021;compensacao-reserva-legal regularizacao-fundiaria unidade-conservacao;compensacao de reserva legal | doacao de imovel | dominio publico | imovel cedente
iat-42-2022;estudo-impacto-ambiental inventario-emissoes;diagnostico climatico | gases de efeito estufa | eia | rima | inventario de emissoes
resolucao-sema-1-2003;recursos-hidricos;
resolucao-sema-1-2007;esgoto-sanitario lodo-esgoto saneamento;saneamento | lodo de esgoto | estacao de tratamento de esgoto | abastecimento de agua
resolucao-sema-10-2004;restauracao-ecologica;programa mata ciliar | nucleo gerencial
"""
LOTE = {}
for linha in DADOS.strip().splitlines():
    slug, tags, ambito = linha.split(';')
    if not slug.startswith('resolucao-'):
        slug = 'portaria-' + slug
    LOTE[slug] = (tags, ambito)

EMENTAS = {
    97: 'Define procedimentos do IAP para o Cadastro Ambiental Rural, a Reserva Legal e o licenciamento.',
    104: 'Estabelece critérios e procedimentos para requerer autorização florestal na modalidade Uso Alternativo do Solo.',
    20: 'Disciplina o cálculo da compensação ambiental de empreendimentos de significativo impacto ambiental.',
    28: 'Estabelece procedimentos para a autorização ambiental de estudos de fauna silvestre no licenciamento.',
    29: 'Estabelece critérios para avaliar a relevância ecológica da fauna e o grau de degradação ambiental da paisagem.',
    300: 'Disciplina a autorização para supressão de vegetação nativa e o resgate de flora.',
    331: 'Regulamenta o aproveitamento de material lenhoso de espécies nativas dos biomas Mata Atlântica e Cerrado.',
    37: 'Disciplina a análise de pedidos de municípios para exercer o licenciamento ambiental de impacto local.',
    404: 'Disciplina a doação de imóveis no interior de unidades de conservação estaduais para compensação de Reserva Legal.',
    42: 'Estabelece a inclusão do Diagnóstico Climático no Estudo de Impacto Ambiental.',
}
NOTAS = '## Notas de transcrição'


def fonte_limpa(linhas):
    return [l for l in linhas if not re.match(
        r'^(Rua Engenheiros? Rebouças, 1206\b|Portaria n[.º°\s]+\d+/\d{4}-GDP Fl\.)', l, re.I)]


def bloco(n, titulo, linhas):
    return f'### {titulo} {{#anexo{n}}}\n\n' + '\n'.join(
        f'- **{titulo.split(" — ")[0]}, linha {i}** {{#anexo{n}_lin{i}}} {l}'
        for i, l in enumerate(linhas, 1)) + '\n\n'


def modelo(n, titulo, descricao):
    return f'### {titulo} {{#anexo{n}}}\n\nModelo de {descricao}.\n\n'


def pendente(n, titulo, fonte=''):
    return f'### {titulo} {{#anexo{n}}}\n\n**Texto pendente de conferência** #anexo-pendente\n\n' + (fonte + '\n\n' if fonte else '')


def diretriz(item, n, titulo, linhas, resumo, atividades, modalidades):
    slug = item['arquivo'] + f'-anexo{n}'
    s = (
        f'---\nanexo: ANEXO {n}\nnorma_mae: "[[{item["arquivo"]}]]"\narquivo: {slug}\n'
        f'tipo_anexo: diretriz-estudo\nestudo: {sia.yq(titulo)}\natividades: [{atividades}]\n'
        f'modalidades: [{modalidades}]\ntags: [estudo-ambiental]\nfonte: {sia.yq(item["link"])}\n---\n\n'
        f'# ANEXO {n} — {titulo}\n\n## Texto do anexo\n\n'
        + '\n'.join(f'- **Anexo {n}, linha {i}** {{#anexo{n}_lin{i}}} {l}' for i, l in enumerate(linhas, 1))
        + f'\n\n## Síntese do conversor (não é texto normativo)\n\n{resumo}\n\nFonte: [SIA]({item["link"]}), Anexo {n}.\n'
    )
    return f'### ANEXO {n} — {titulo} {{#anexo{n}}}\n\n[[{slug}|Texto e síntese]]\n\n', {slug: s}


def pagina_dioe(item, n):
    url = item['link_pdf'].rsplit('/', 1)[0] + f'/{n}'
    arquivo = Path(sia.CACHE) / f'{item["arquivo"]}-{n}.pdf'
    if not arquivo.exists():
        with urllib.request.urlopen(url, timeout=30) as resposta:
            arquivo.write_bytes(resposta.read())
    return arquivo, url


def anexos_dioe(item, paginas, numero):
    """Lê a posição dos elementos do Diário Oficial para manter as colunas."""
    import fitz

    partes = [f'### ANEXO {numero} {{#anexo{numero}}}', '']
    tabela = linha = 0
    for num in paginas:
        arquivo, url = pagina_dioe(item, num)
        with fitz.open(arquivo) as doc:
            p = doc[0]
            tabelas = [t for t in p.find_tables().tables if t.bbox[1] > 50]
            eventos = [(t.bbox[1], 0, t) for t in tabelas]
            for b in p.get_text('dict')['blocks']:
                for l in b.get('lines', []):
                    x0, y0, x1, y1 = l['bbox']
                    meio = ((x0+x1)/2, (y0+y1)/2)
                    if y0 < 54:
                        continue
                    if any(fitz.Rect(t.bbox).contains(meio) for t in tabelas):
                        continue
                    texto = ''.join(sp['text'] for sp in l['spans']).strip()
                    if not texto or re.fullmatch(r'\d+/202[23]', texto):
                        continue
                    eventos.append((y0, 1, texto))
            partes += [f'[Diário Oficial, p. {num}]({url})', '']
            for _, tipo, conteudo in sorted(eventos, key=lambda e: e[:2]):
                if tipo == 0:
                    tabela += 1
                    anteriores = [''] * conteudo.col_count
                    for i, dados in enumerate(conteudo.extract(), 1):
                        if not any(d and d.strip() for d in dados):
                            continue
                        celulas = []
                        for coluna, d in enumerate(dados):
                            if d is None:
                                d = anteriores[coluna]
                            else:
                                d = ' '.join(d.split())
                                anteriores[coluna] = d
                            celulas.append(d.replace('|', r'\|'))
                        partes.append(f'- **Anexo {numero}, tabela {tabela}, linha {i}** {{#anexo{numero}_tab{tabela}_lin{i}}} ' + ' | '.join(celulas).rstrip())
                elif m := re.fullmatch(r'ANEXO (II|III|IV|V|VI)', conteudo):
                    numero = ('I', 'II', 'III', 'IV', 'V', 'VI').index(m[1]) + 1
                    tabela = linha = 0
                    partes += ['', f'### ANEXO {numero} {{#anexo{numero}}}', '']
                elif conteudo.strip() != 'ANEXO I':
                    linha += 1
                    partes.append(f'- **Anexo {numero}, linha {linha}** {{#anexo{numero}_lin{linha}}} {conteudo}')
            partes.append('')
    return '\n'.join(partes) + '\n'


def sema_saneamento(s, item, linhas):
    inicio = linhas.index('ANEXOS:')
    fim = s.index('## Relação com outras normas')
    # A separação automática identificou artigos citados dentro do anexo como artigos normativos.
    ass = '**Assinaturas** {#assinaturas} ' + ' – '.join(linhas[inicio-2:inicio])
    s = s[:s.index('**Assinaturas**')] + ass + '\n\n' + s[fim:]
    anexos = {}
    texto = modelo(1, 'ANEXO 1', 'Cadastro de Empreendimentos de Saneamento')
    texto += modelo(2, 'ANEXO 2', 'certidão do município quanto ao uso e ocupação do solo')
    dados = (
        (3, 'Plano de Controle Ambiental Simplificado — PCAS',
         'Identificar o empreendimento e a responsabilidade técnica. Caracterizar o meio, indicar monitoramento e descrever medidas mitigadoras e compensatórias.', 'las'),
        (4, 'Relatório Ambiental Prévio — RAP',
         'Caracterizar o empreendimento, o corpo receptor e a área de influência. Incluir o estudo de autodepuração ou a outorga prévia nas hipóteses indicadas.', 'lp'),
        (5, 'Plano de Controle Ambiental — PCA',
         'Caracterizar o projeto e suas condições de operação, indicar medidas de controle, monitoramento e responsabilidade técnica.', 'li'),
    )
    for n, titulo, resumo, licenca in dados:
        i = linhas.index(f'ANEXO {n}')
        j = linhas.index(f'ANEXO {n+1}')
        corpo = linhas[i+1:j]
        if n == 3:
            modelo_inicio = corpo.index('EMPREENDEDOR')
            modelo_fim = corpo.index('TELEFONE')
            corpo = corpo[:modelo_inicio] + corpo[modelo_fim+1:]
        parte, novos = diretriz(item, n, titulo, corpo, resumo, 'saneamento', licenca)
        texto += parte
        anexos.update(novos)
    i = linhas.index('ANEXO 6')
    j = linhas.index('ANEXO 6A')
    texto += bloco(6, 'ANEXO 6 — Critérios para utilização agrícola de lodo de ETE', linhas[i+1:j])
    for n, letra in enumerate('ABCDEFGH', 7):
        i = linhas.index('ANEXO 6' + letra)
        j = linhas.index('ANEXO 6' + chr(ord(letra)+1)) if letra != 'H' else len(linhas)
        if letra == 'F':
            texto += modelo(n, 'ANEXO 6F', 'declaração da UGL ao proprietário e ao responsável pela área de aplicação')
        elif letra == 'H':
            parte, novo = diretriz(item, n, 'Roteiro para elaboração do projeto agronômico', linhas[i+1:j],
                                   'Caracterizar a ETE ou UGL, o lodo e as áreas. Calcular a taxa e planejar armazenamento, transporte, aplicação, manejo e relatório de operação.', 'lodo-esgoto', '')
            texto += parte.replace('ANEXO 14 —', 'ANEXO 6H —', 1)
            anexos.update({slug: md.replace('anexo: ANEXO 14', 'anexo: ANEXO 6H').replace('# ANEXO 14 —', '# ANEXO 6H —', 1)
                           for slug, md in novo.items()})
        else:
            texto += bloco(n, 'ANEXO 6' + letra, linhas[i+1:j])
    texto += modelo(15, 'ANEXO 6I', 'Cadastro de caracterização de unidade de gerenciamento de lodo de esgoto sanitário para uso agrícola')
    s = inserir_anexo(s, texto)
    s = nota(s, 'O SIA mistura linhas de tabelas e de colunas dos anexos 6 a 6H. As entradas do cadastro 6I só aparecem no índice e o Anexo 6E está entremeado no 6G. As linhas foram mantidas na ordem disponível e precisam ser cotejadas com a publicação antes do uso de valores. O cadastro dos Anexos 1 e 6I aparece no índice. O corpo dos modelos não foi transcrito.')
    return s, anexos


def quadros_fauna(s, linhas):
    i = next(i for i, l in enumerate(linhas) if l.startswith('I. Aplicável Laudo'))
    j = next(j for j in range(i, len(linhas)) if linhas[j].startswith('§1º.'))
    tabela = 0
    dados = {}
    for l in linhas[i:j]:
        if re.match(r'^I{1,3}\. Aplicável', l):
            tabela += 1
            dados[tabela] = [l.split('. ', 1)[1], []]
        elif l.startswith('Tipo de área'):
            continue
        elif l.startswith('entre '):
            dados[tabela][1][-1][1] += ' ' + l
        else:
            if m := re.match(r'^(Urbana|Rural) (.*)', l):
                area, l = m.groups()
            dados[tabela][1].append([area, l])
    for n, (rotulo, registros) in dados.items():
        original = next(l for l in s.splitlines() if f'{{#art17_cpt_inc{n}}}' in l)
        cab = original.split('} ', 1)[0] + '} ' + rotulo
        novas = []
        for i, (area, texto) in enumerate(registros, 1):
            if n == 1:
                m = re.fullmatch(r'(.*) (LTFau(?: \+ LR)?)', texto)
                assert m, texto
                texto = m[1] + ' | Tipo de documento: ' + m[2]
            novas.append(f'  - **Art. 17, quadro {n}, linha {i}** {{#art17_tab{n}_lin{i}}} Tipo de área: {area} | Tipo de intervenção: {texto}')
        s = trocar(s, original, cab + '\n' + '\n'.join(novas))
    return s


def revisar(item, s):
    slug = item['arquivo']
    tags, _ = LOTE[slug]
    n = int(slug.split('-')[-2])
    linhas = fonte_limpa(sia.campos(sia.baixar(item['link']))['linhas'])
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    if slug.startswith('portaria-') and n in EMENTAS:
        anterior = json.loads(ler(s, 'ementa'))
        s = campo(s, 'ementa', sia.yq(EMENTAS[n]))
        s = re.sub(r'^> \*\*Ementa[^\n]*$', '> **Ementa (síntese editorial):** ' + EMENTAS[n], s, count=1, flags=re.M)
        s = nota(s, f'Síntese editorial a partir do texto. Ementa do rascunho: “{anterior}”.')
    anexos = {}
    falsas_ausencias = {20, 29, 37, 42, 104, 331, 404}
    if slug == 'resolucao-sema-1-2007':
        s, anexos = sema_saneamento(s, item, linhas)
        s = nota(s, 'O art. 16 traz “evogada”. A cláusula genérica requer confronto de compatibilidade. No quadro do art. 6º, conferir o alinhamento das colunas LP, LI, LO, LAS e outorga na publicação.')
    elif slug == 'resolucao-sema-1-2003':
        for i in range(1, 4):
            s = re.sub(rf'\*\*Disposição {i} \(sem numeração no original\)\*\* \{{#disposicao{i}\}} {i}\. ', f'**Item {i}** {{#disposicao{i}}} ', s)
        s = re.sub(r'^- O ato não tem artigos: .*$', '- A resolução usa itens numerados de 1 a 3.', s, flags=re.M)
        s = nota(s, 'O grupo foi instituído para entregar relatório em 20 dias. A cláusula genérica de revogação não identifica atos.')
    elif slug == 'resolucao-sema-10-2004':
        s = s.replace('**Disposição', '**Linha').replace(' (sem numeração no original)**', '**')
        s = nota(s, 'A cláusula genérica de revogação não identifica atos. As designações nominais correspondem à composição indicada na publicação.')
    elif n == 97:
        s = s.replace(' .\n', '.\n').replace('decreto-estadual-6660-2008', 'decreto-federal-6660-2008')
        s = nota(s, 'Conferir a sobreposição com as Portarias 249/2013 e 311/2018 sobre Reserva Legal em área urbana. O art. 16 é genérico.')
    elif n == 104:
        s = s.replace('decreto-estadual-6514-2008', 'decreto-federal-6514-2008')
        i, j = linhas.index('ANEXO I'), linhas.index('ANEXO II')
        parte, anexos = diretriz(item, 2, 'Termo de referência para inventário florestal e florístico e levantamento fitossociológico',
                                 linhas[j+1:], 'Identificar imóvel, projeto e responsáveis. Descrever a área e o método de amostragem ou censo, apresentar planilhas e resultados fitossociológicos, enquadrar a vegetação e indicar cronograma.', 'uso-alternativo-solo', '')
        s = artigos_finais(s, linhas, 18, 'EVERTON LUIZ DA COSTA SOUZA – Diretor-Presidente do Instituto Água e Terra',
                            bloco(1, 'ANEXO I — Documentação para solicitação de UAS', linhas[i+1:j]) + parte)
    elif n == 20:
        i = linhas.index('ANEXO I')
        fim = linhas.index('EVERTON LUIZ DA COSTA SOUZA')
        parte = bloco(1, 'ANEXO I — Metodologia para a gradação de impacto ambiental', linhas[i+1:fim])
        s = artigos_finais(s, linhas, 9, ' – '.join(linhas[fim:]), parte)
        s = s.replace('decreto-estadual-4340-2002', 'decreto-federal-4340-2002').replace('decreto-estadual-6848-2009', 'decreto-federal-6848-2009')
        s = nota(s, 'O preâmbulo cita 12/02/2000 para a Lei 9.985, promulgada em 18/07/2000.')
        s = nota(s, 'Foram removidos os cabeçalhos de página e o endereço repetido do órgão. O anexo consta do SIA com células exportadas como linhas de texto. Conferir a posição dos dados e os limites no DIOE nº 10.858, pp. 41–44, antes de calcular a compensação. O inciso V do art. 2º é repetido na fonte. A cláusula do art. 8º é genérica.')
    elif n == 250:
        for art in (1,2,3):
            inicio = next(i for i,l in enumerate(linhas) if l.startswith(f'Art. {art}º'))
            fim = next(j for j in range(inicio+1,len(linhas)) if linhas[j].startswith(('Art.', '§')))
            anc = f'art{art}_cpt'
            linha = next(l for l in s.splitlines() if f'{{#{anc}}}' in l)
            prefixo = linha.split('} ',1)[0] + '} '
            corpo = re.sub(r'^Art\. \d+º\. ', '', linhas[inicio])
            corpo = sia.ligar(corpo, slug, 'portaria-iat', set())
            entradas = [f'- **Art. {art}º, marcador {i}** {{#{anc}_mrc{i}}} {l}' for i,l in enumerate(linhas[inicio+1:fim],1)]
            s = trocar(s, linha, prefixo + corpo + '\n' + '\n'.join(entradas))
        s = nota(s, 'O SIA informa alteração da composição pela [[portaria-iat-64-2024|Portaria IAT 64/2024]]. O quadro reproduz a composição publicada em 2020.')
        s = nota(s, 'O considerando indica 12/02/2000 para a Lei 9.985, de 18/07/2000.')
    elif n == 28:
        s = quadros_fauna(s, linhas)
        s = nota(s, 'O considerando denomina “Portaria CONAMA nº 237” e “Portaria CEMA/PR nº 107”. São as Resoluções CONAMA 237/1997 e CEMA 107/2020. Conferir também a denominação da Resolução SEDEST 9/2021.')
        for texto, alvo in (
            ('Portaria CONAMA nº 237, de 19 de dezembro de 1997', 'resolucao-conama-237-1997'),
            ('Portaria CEMA/PR nº 107, de 09 de setembro de 2020', 'resolucao-cema-107-2020'),
            ('Portaria SEDEST nº 9, de 23 de fevereiro de 2021', 'resolucao-sedest-9-2021'),
        ):
            s = s.replace(texto, f'[[{alvo}|{texto}]]', 1)
        s = nota(s, 'As tabelas do art. 17 repetem o tipo de área em linhas onde o original usa células compartilhadas.')
    elif n == 29:
        parte = anexos_dioe(item, range(30,35), 1)
        url = item['link_pdf'].rsplit('/', 1)[0] + '/35'
        parte += (
            f'\n[Diário Oficial, p. 35]({url})\n\n'
            '- **Anexo VI, tabela 2, linha 8** {#anexo6_tab2_lin8} F | 04 | 04/ano com intervalos sazonais, durante a LI | '
            '04/ano com intervalos sazonais durante os dois primeiros anos da LO, com continuidade avaliada após este período.\n'
            '- **Anexo VI, observação** {#anexo6_observacao} Obs.: Deverão ser seguidas as diretrizes e orientações técnicas acerca do desenho e esforço amostrais, '
            'assim como os procedimentos metodológicos minimamente necessários para os estudos de fauna, regulamentadas pelo órgão ambiental licenciador.\n\n'
        )
        s = inserir_anexo(s, parte)
        s = nota(s, 'Anexos recuperados do DIOE nº 11.351, pp. 30–35. A sequência de títulos salta do IV ao VI. As linhas de tabelas mantêm a ordem das colunas e repetem células compartilhadas. Conferir fórmulas e o alinhamento das tabelas com a publicação.')
    elif n == 300:
        s = inserir_anexo(s, ''.join(pendente(i, f'ANEXO {rot}') for i,rot in enumerate(('I','II','III','IV','V','VI','VII'),1)))
        s = nota(s, 'O endereço de anexos do art. 36 retornou 404. Os Anexos I a VII não constam na ficha do SIA.')
    elif n == 331:
        i = linhas.index('ANEXO I')
        s = artigos_finais(s, linhas, 16, 'EVERTON LUIZ DA COSTA SOUZA – Diretor Presidente do Instituto Água e Terra',
                            bloco(1, 'ANEXO I — Procedimento no SINAFLOR e consignação de crédito para o DOF', linhas[i+1:]))
    elif n == 37:
        s = s.replace('Anexo I da [[resolucao-cema-110-2021|', 'Anexo I da [[resolucao-cema-110-2021#anexo1|')
        s = nota(s, 'O Anexo I mencionado pertence à Resolução CEMA 110/2021.')
    elif n == 386:
        s = inserir_anexo(s, pendente(1, 'ANEXO I — Quantidades de mudas') + modelo(2, 'ANEXO II', 'cadastro REFLOR') + modelo(3, 'ANEXO III', 'Termo de Contrapartida'))
        s = nota(s, 'O SIA não traz o quadro de quantidades do Anexo I nem os dois modelos mencionados.')
    elif n == 404:
        s = nota(s, 'O art. 16 menciona certidão do Anexo III da IN IAT 1/2020. O Anexo III sob esse número na base traz um modelo de declaração para doação. Conferir a remissão e a versão aplicável.')
    elif n == 42:
        i = linhas.index('ANEXO I')
        parte, anexos = diretriz(item, 1, 'Diagnóstico Climático em EIA/RIMA', linhas[i+1:],
                                 'Integrar o diagnóstico às análises de viabilidade e de alternativas. Inventariar emissões e remoções, caracterizar impactos sobre serviços ecossistêmicos e propor medidas de mitigação, compensação e monitoramento.', 'eia-rima', 'lp')
        parte += matrizes(item)
        s = artigos_finais(s, linhas, 9, 'JOSÉ VOLNEI BISOGNIN – Diretor-Presidente do Instituto Água e Terra, em exercício', parte)
        s = nota(s, 'Matrizes exemplificadoras dos Anexos II e III recuperadas do DIOE nº 11.126, pp. 64–65. As linhas preservam a ordem das colunas da publicação.')
    if n in falsas_ausencias:
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
    if n in (20, 104, 331, 42) or slug == 'resolucao-sema-1-2007':
        s = re.sub(r'^- Conferência automática do parser: .*\n', '', s, flags=re.M)
    if anexos:
        s = trocar(s, '\nfonte:', '\nanexos: ' + sia.fm_list(anexos) + '\nfonte:')
    return s, anexos


def atualizar_consultas(textos, revogado):
    caminho = CONSULTAS / 'ambitos.json'
    original = caminho.read_text(encoding='utf-8')
    existentes = json.loads(original)['ambitos']
    linhas = [f'  "{slug}": {json.dumps(ambito.split(" | "))},'
              for slug, (_, ambito) in LOTE.items() if ambito and slug not in existentes]
    if linhas:
        marco = ' "ambitos": {\n'
        caminho.write_text(trocar(original, marco, marco + '\n'.join(linhas) + '\n'), encoding='utf-8')
    caminho = CONSULTAS / 'uso-normas.csv'
    with caminho.open(encoding='utf-8-sig', newline='') as f:
        linhas = list(csv.reader(f, delimiter=';'))
    existentes = {r[0] for r in linhas if r}
    for r in linhas:
        if r and r[0] == revogado:
            r[4] = 'revogada'
    for slug, s in textos.items():
        if slug not in existentes:
            linhas.append([slug, ler(s, 'norma'), ler(s, 'tipo'), 'estadual', ler(s, 'situacao'),
                           json.loads(ler(s, 'ementa')), 'norma', LOTE[slug][1], 'incluída na conversão', ''])
    with caminho.open('w', encoding='utf-8-sig', newline='') as f:
        csv.writer(f, delimiter=';', lineterminator='\n').writerows(linhas)


def revogar_97():
    alvo = 'portaria-iap-97-2012'
    p = RAIZ / 'normas' / (alvo + '.md')
    s = p.read_text(encoding='utf-8')
    autor = 'portaria-iat-28-2023'
    revogadores = set(re.findall(r'\[\[([a-z0-9-]+)\]\]', ler(s, 'revogado_por')))
    if autor in revogadores:
        return alvo
    remissao = f'[[{autor}#art59|art. 59 da Portaria IAT 28/2023]]'
    s = campo(s, 'situacao', 'revogada')
    s = campo(s, 'revogado_por', sia.fm_list(revogadores | {autor}))
    s = trocar(s, '\n**Preâmbulo**', f'\n> **Situação:** Revogada pelo {remissao}.\n\n**Preâmbulo**')
    s = trocar(s, NOTAS, '## Histórico de alterações {#historico-alteracoes}\n\n'
               '| Norma | Dispositivo | Efeito |\n|---|---|---|\n'
               f'| {remissao} | Art. 59 | Revogação integral em 01/02/2023. |\n\n' + NOTAS)
    p.write_text(s, encoding='utf-8')
    return alvo


def main():
    fila = sia.ler_fila()
    textos, anexos = {}, {}
    for item in fila:
        slug = item['arquivo']
        if slug not in LOTE:
            continue
        s = (RAIZ / 'normas' / (slug + '.md')).read_text(encoding='utf-8')
        textos[slug], novos = revisar(item, s)
        anexos.update(novos)
    assert textos.keys() == LOTE.keys()
    revogado = revogar_97()
    for slug, s in textos.items():
        corpo = s.split('\n---\n', 1)[1].split(NOTAS)[0]
        citadas = set(re.findall(r'\[\[([a-z0-9-]+)[#|\]]', corpo)) - {slug} - set(anexos)
        s = campo(s, 'cita', sia.fm_list(citadas))
        (RAIZ / 'normas' / (slug + '.md')).write_text(s, encoding='utf-8')
    for slug, s in anexos.items():
        (RAIZ / 'normas' / 'anexos' / (slug + '.md')).write_text(s, encoding='utf-8')
    atualizar_consultas(textos, revogado)
    revogadas = {'portaria-iap-143-2015': 'portaria-iat-386-2020',
                 'portaria-iat-266-2022': 'portaria-iat-300-2022'}
    for item in fila:
        if item['arquivo'] in revogadas and item['situacao'] == 'pendente' and item['fonte'] == 'sia':
            item.update(situacao='descartada', lote='cx-003', responsavel='codex',
                        obs=(item['obs'] + ' Revogada por ' + revogadas[item['arquivo']]).strip())
    with open(sia.FILA, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fila[0], delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(fila)
    sia.marcar(set(LOTE), 'convertida', 'cx-003', responsavel='codex')


if __name__ == '__main__':
    main()
