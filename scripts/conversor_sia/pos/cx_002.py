"""Reaplica a revisão do cx-002 sobre os rascunhos gerados pelo SIA."""
import csv
import json
import re

from cx_001 import RAIZ, CONSULTAS, sia, campo, ler, nota, trocar

DADOS = {
    '249-2013': ('reserva-legal app licenciamento-ambiental', 'reserva legal | sicar | imovel rural | compensacao de reserva legal'),
    '269-2014': ('unidade-conservacao', 'unidade de conservacao | gerente de unidade de conservacao'),
    '302-2013': ('viveiro semente restauracao-ecologica educacao-ambiental', 'doacao de mudas | doacao de sementes | viveiro florestal | cadastro do silvicultor'),
    '311-2018': ('reserva-legal area-verde-urbana expansao-urbana', 'reserva legal | area verde urbana | expansao urbana | parcelamento do solo'),
    '35-2010': ('estudo-ambiental responsavel-tecnico', 'consultor ambiental | consultoria ambiental | cadastro voluntario de consultores'),
    '38-2010': ('estudo-impacto-ambiental responsavel-tecnico licenciamento-ambiental', 'eia | epia | rima | equipe tecnica multidisciplinar | consultoria ambiental'),
    '48-2011': ('semente especie-ameacada', 'pinhao | pinha | araucaria | pinheiro do parana'),
    '55-2014': ('reserva-legal area-verde-urbana restauracao-ecologica', 'realocacao de reserva legal | retificacao de reserva legal | readequacao de reserva legal'),
    '63-2006': ('autorizacao-florestal especie-ameacada supressao-vegetacao', 'corte de araucaria | pinheiro do parana | limpeza de reflorestamento | formulario d'),
    '73-2017': ('reserva-legal', 'realocacao de reserva legal | retificacao de reserva legal | readequacao de reserva legal'),
    '79-2018': ('area-umida regularizacao reserva-legal', 'area umida | solo hidromorfico | entorno protetivo | planicie de inundacao'),
    '8-2008': ('mineracao licenciamento-ambiental empreendimento-rodoviario', 'cascalheira | cascalho | estrada vicinal | desmonte de materiais'),
    '86-2012': ('anuencia licenciamento-ambiental estudo-impacto-ambiental', 'rio tibagi | bacia do tibagi | aproveitamento hidraulico | funai'),
    '91-2018': ('licenciamento-ambiental autorizacao-florestal responsavel-tecnico', ''),
    '97-2012': ('fauna autorizacao-ambiental licenciamento-ambiental monitoramento', 'manejo de fauna | levantamento de fauna | resgate de fauna | monitoramento de fauna'),
}
LOTE = {'portaria-iap-' + chave: chave for chave in DADOS}
PUBLICACAO = {
    '249-2013': ('2013-09-10', '9040, p. 110'),
    '302-2013': ('2013-11-27', '9094, pp. 38–39'),
    '55-2014': ('2014-03-25', '9172, pp. 92–93'),
    '73-2017': ('2017-05-08', '9939, p. 137'),
    '86-2012': ('2012-05-25', '8721, p. 49'),
    '97-2012': ('2012-06-05', '8728, p. 97'),
}
EMENTAS = {
    '269-2014': 'Designa gerentes para as unidades de conservação administradas pelo IAP.',
    '311-2018': 'Disciplina a Reserva Legal de imóveis rurais inseridos em perímetro urbano ou de expansão urbana.',
    '38-2010': 'Estabelece critérios de composição e qualificação das equipes responsáveis por EPIA e RIMA.',
    '73-2017': 'Institui Câmara Técnica Setorial e define procedimentos relativos à realocação, retificação e readequação de Reserva Legal.',
    '79-2018': 'Define critérios para uso e regularização de áreas úmidas rurais não consolidadas e de seus entornos protetivos.',
    '86-2012': 'Exige encaminhamento à FUNAI de solicitações de licenciamento na Bacia do Tibagi nas hipóteses do art. 1º.',
    '91-2018': 'Disciplina a análise de processos de licenciamento ambiental e identifica os técnicos habilitados no IAP.',
}
ROMANOS = ('I', 'II', 'III')
RELACAO = '## Relação com outras normas'
NOTAS = '## Notas de transcrição'


def substituir_linha(s, ancora, texto):
    return trocar(s, next(l for l in s.splitlines() if '{#' + ancora + '}' in l), texto)


def artigos_finais(s, linhas, artigo, assinatura, anexos):
    """Separa o último artigo, as assinaturas e os anexos do ato."""
    original = next(l for l in linhas if re.match(rf'^Art(?:igo)?\.?\s*{artigo}(?!\d)', l))
    original = re.sub(r'^Art(?:igo)?\.?\s*\d+\s*[º°o]?\s*[-–—.]?\s*', '', original)
    i = re.search(rf'^\*\*Art\. .*?\{{#art{artigo}_cpt\}} ', s, re.M)
    fim = s.index(RELACAO, i.end())
    original = sia.ligar(original, ler(s, 'arquivo'), 'portaria-iap', set())
    return s[:i.end()] + original + '\n\n---\n\n**Assinaturas** {#assinaturas} ' + assinatura + '\n\n' + anexos + '\n' + s[fim:]


def inserir_anexo(s, texto):
    return trocar(s, RELACAO, texto + '\n' + RELACAO)


def linhas_anexo(n, linhas):
    return '\n'.join(f'- **Anexo {ROMANOS[n-1]}, linha {i}** {{#anexo{n}_lin{i}}} {texto}'
                     for i, texto in enumerate(linhas, 1)) + '\n'


def diretrizes_fauna(s, linhas, item):
    resumos = (
        'Identificar o empreendimento e a equipe. Apresentar desenho amostral e procedimentos para cada grupo de fauna. Indicar áreas de estudo, registros bibliográficos e o tratamento dos dados.',
        'Indicar responsáveis, locais e fases de intervenção. Descrever busca, captura, relocação e destino, incluindo atendimento de animais feridos e registros de execução.',
        'Definir áreas amostrais e de controle, métodos, cronograma anterior à instalação e das fases seguintes, indicadores, metas e comparação dos índices de biodiversidade.',
    )
    anexos = []
    arquivos = {}
    for n, romano in enumerate(ROMANOS, 1):
        i = linhas.index('ANEXO ' + romano)
        fim = linhas.index('ANEXO ' + ROMANOS[n]) if n < len(ROMANOS) else len(linhas)
        titulo = linhas[i + 1]
        slug = item['arquivo'] + f'-anexo{n}'
        anexos.append(f'### ANEXO {romano} — {titulo} {{#anexo{n}}}\n\n[[{slug}|Texto e síntese]]\n')
        arquivos[slug] = (
            f'---\nanexo: ANEXO {romano}\nnorma_mae: "[[{item["arquivo"]}]]"\narquivo: {slug}\n'
            f'tipo_anexo: diretriz-estudo\nestudo: {sia.yq(titulo)}\natividades: [manejo-fauna]\n'
            f'modalidades: []\ntags: [fauna, licenciamento-ambiental]\nfonte: {sia.yq(item["link"])}\n---\n\n'
            f'# ANEXO {romano} — {titulo}\n\n## Texto do anexo\n\n' + linhas_anexo(n, linhas[i + 2:fim]) +
            f'\n## Síntese do conversor (não é texto normativo)\n\n{resumos[n-1]}\n\nFonte: [SIA]({item["link"]}), Anexo {romano}.\n'
        )
    s = artigos_finais(s, linhas, 9, ' – '.join(linhas[linhas.index('ANEXO I')-2:linhas.index('ANEXO I')]), '\n'.join(anexos))
    s = trocar(s, '\nfonte:', '\nanexos: ' + sia.fm_list(arquivos) + '\nfonte:')
    return s, arquivos


def revisar(s, item):
    chave = LOTE[item['arquivo']]
    linhas = sia.campos(sia.baixar(item['link']))['linhas']
    linhas = [linha for linha in linhas if not re.match(r'Continuação da Portaria', linha, re.I)]
    s = campo(s, 'tags', '[' + ', '.join(sorted(DADOS[chave][0].split())) + ']')
    if chave in EMENTAS:
        original = json.loads(ler(s, 'ementa'))
        s = campo(s, 'ementa', sia.yq(EMENTAS[chave]))
        s = re.sub(r'^> \*\*Ementa[^\n]*$', '> **Ementa (síntese editorial):** ' + EMENTAS[chave], s, count=1, flags=re.M)
        s = nota(s, f'Ementa editorial baseada nos dispositivos. Ementa do cadastro do SIA: “{original}”.')
    if chave in PUBLICACAO:
        data, edicao = PUBLICACAO[chave]
        if '\ndata_publicacao:' not in s:
            s = trocar(s, '\norgao:', f'\ndata_publicacao: {data}\norgao:')
        s = re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)
        s = nota(s, 'Publicação no DIOE nº ' + edicao + '.')
    if re.search(r'revoga[^.]{0,45}disposi', ' '.join(linhas), re.I):
        s = nota(s, 'Cláusula de revogação das disposições em contrário. Conferir incompatibilidades antes de aplicar a atos específicos.')
    if chave == '311-2018':
        s = nota(s, 'O considerando que cita a Lei 13.178/2015 descreve revogações feitas por essa lei. A cláusula final da Portaria é genérica. Conferir a sobreposição com as disposições urbanas da Portaria 249/2013.')
    if chave in ('249-2013', '55-2014'):
        s = s.replace('decreto-estadual-6660-2008', 'decreto-federal-6660-2008')
        s = nota(s, 'A referência ao Decreto 6.660/2008 aponta para o regulamento federal da Lei da Mata Atlântica.')
    anexos = {}
    if chave == '269-2014':
        linha = next(l for l in s.splitlines() if '{#art2_cpt}' in l)
        titulo = 'Gerentes das Unidades de Conservação do IAP'
        tabela = re.findall(r'^(\d+) (.+?) (ER[A-Z]+) (.+)$', '\n'.join(linhas), re.M)
        assert len(tabela) == 46, len(tabela)
        corpo = [linha.split(' ' + titulo)[0], '', titulo, '']
        for i, gerente, regional, uc in tabela:
            corpo.append(f'- **Art. 2º, quadro, linha {i}** {{#art2_cpt_tab1_lin{i}}} Nº: {i} | Gerente: {gerente} | Escritório Regional: {regional} | Unidade de Conservação: {uc}')
        s = trocar(s, linha, '\n'.join(corpo))
        s = nota(s, 'A tabela do SIA pula do nº 37 para o 40. Numeração conservada.')
    elif chave == '302-2013':
        inicio = linhas.index('Cadastro do Silvicultor')
        fim = linhas.index('ANEXO 2')
        tabela = ['### ANEXO II — Limites de doação de mudas {#anexo2}', '']
        celula = r'(\d[\d.]*|Não serão fornecidas para esta finalidade)'
        for i, linha in enumerate(linhas[fim + 4:], 1):
            m = re.fullmatch(r'(.+?) ' + ' '.join([celula] * 3), linha)
            assert m, linha
            tabela.append(f'- **Anexo II, tabela 1, linha {i}** {{#anexo2_tab1_lin{i}}} Finalidade/modalidade: {m[1]} | Tubete de 115 cc: {m[2]} | Tubete de 280 cc: {m[3]} | Tubete de 3,6 L: {m[4]}')
        modelo = '### ANEXO I {#anexo1}\n\nModelo de Cadastro do Silvicultor\n\n'
        instrucoes = [l for l in linhas[inicio:fim] if l.startswith(('ORIENTAÇÕES TÉCNICAS E ANOTAÇÕES REFERENTE AO PLANTIO', 'OBS.: AS MUDAS'))]
        assert len(instrucoes) == 2
        modelo += linhas_anexo(1, instrucoes).replace('PLANTIORealizar', 'PLANTIO — Realizar') + '\n'
        s = artigos_finais(s, linhas, 22, ' – '.join(linhas[inicio-2:inicio]), modelo + '\n'.join(tabela) + '\n')
        s = s.replace('portaria-iap-83-2003', 'portaria-iap-83-2013').replace('[[portaria-iap-83-2013|Portaria 83/03]]/2013', '[[portaria-iap-83-2013|Portaria 83/03/2013]]')
        s = nota(s, 'A grafia “83/03/2013” aparece no DIOE p. 39. A numeração salta do art. 2º para o 4º no SIA e no DIOE. O ato de março de 2013 tem o mesmo objeto e número 83. O art. 8º e a tabela indicam 1.000 mudas de 115 cc para educação ambiental. O art. 13 limita a modalidade de 280 cc a 500 mudas.')
    elif chave == '35-2010':
        s = re.sub(r'(^\*\*Assinaturas\*\* .*?Paraná) – ANEXO À PORTARIA[^\n]*', r'\1', s, flags=re.M)
        s = inserir_anexo(s, '### ANEXO {#anexo1}\n\nModelos de cadastro de consultor ambiental (pessoa física) e de empresa de consultoria ambiental (pessoa jurídica).\n')
        s = nota(s, 'O art. 20 fixa a vigência em 22/03/2010. A publicação é de 04/03/2010.')
    elif chave == '38-2010':
        s = re.sub(r'(^\*\*Assinaturas\*\* .*?Paraná) – ANEXO À PORTARIA[^\n]*', r'\1', s, flags=re.M)
        i = next(i for i, l in enumerate(linhas) if l.startswith('Tabela I –'))
        quadros = ['### ANEXO — Tabelas de pré-qualificação {#anexo1}', '']
        t = n = 0
        for l in linhas[i:]:
            if l.startswith('Tabela '):
                t += 1
                n = 0
                quadros += ['', '#### ' + l, '']
            elif not l.startswith('ITEM DE PRÉ-QUALIFICAÇÃO'):
                n += 1
                m = re.fullmatch(r'(.+?) (\d+)(?: (\d+))?', l)
                assert m, l
                if l.startswith('PONTUAÇÃO MÁXIMA '):
                    quadros.append(f'- **Anexo, tabela {t}, linha {n}** {{#anexo1_tab{t}_lin{n}}} {l}')
                    continue
                peso = f' | Peso: {m[3]}' if m[3] else ''
                quadros.append(f'- **Anexo, tabela {t}, linha {n}** {{#anexo1_tab{t}_lin{n}}} {m[1]} | Pontuação máxima: {m[2]}{peso}')
        s = inserir_anexo(s, '\n'.join(quadros) + '\n')
        s = nota(s, 'O art. 4º menciona incisos do art. 2º. O art. 2º não tem incisos e as questões estão no art. 3º. O art. 7º traz “RIAM”, preservado. As colunas das três tabelas foram separadas a partir do SIA.')
    elif chave == '48-2011':
        s = nota(s, 'O DIOE nº 8433, p. 20, imprime “Artigo 10”, “20”, “30” e “40”. Preservada a numeração da publicação.')
    elif chave == '86-2012':
        s = nota(s, 'O art. 2º traz “entra em partir da data de sua publicação”. Preservada a grafia do SIA.')
    elif chave == '63-2006':
        i = linhas.index('INSTRUÇÃO TÉCNICA DIDEF/IAP Nº 001/2006')
        s = re.sub(r'(^\*\*Assinaturas\*\* .*?Diretor Presidente do IAP) – .*$', r'\1', s, flags=re.M)
        s = inserir_anexo(s, '### INSTRUÇÃO TÉCNICA DIDEF/IAP Nº 001/2006 {#anexo1}\n\n' + linhas_anexo(1, linhas[i+1:]))
        s = nota(s, 'A ficha do SIA inclui a Instrução Técnica ao final. O art. 2º, III, chama-a “Orientação Técnica”. Mantidas ambas as denominações em seus locais.')
    elif chave == '73-2017':
        l = next(l for l in s.splitlines() if '{#art9_cpt}' in l)
        cab, *nomes = l.split(' • ')
        assert len(nomes) == 9
        s = trocar(s, l, cab + '\n' + '\n'.join(f'- **Art. 9º, marcador {i}** {{#art9_cpt_mrc{i}}} {nome}' for i, nome in enumerate(nomes, 1)))
        s = nota(s, 'Conferir a sobreposição com a Portaria IAP 55/2014, em especial quanto à competência para decidir pedidos de realocação.')
    elif chave == '79-2018':
        l = next(l for l in s.splitlines() if '{#art6_cpt}' in l)
        cab, tabela = l.split(' Declividade (%)')
        assert '< 8 30 40 50 8 – 20 50 60 70 >20 70 80 90' in tabela
        dados = [('< 8', 30, 40, 50), ('8 – 20', 50, 60, 70), ('>20', 70, 80, 90)]
        s = trocar(s, l, cab + '\n' + '\n'.join(
            f'- **Art. 6º, tabela, linha {i}** {{#art6_cpt_tab1_lin{i}}} Declividade (%): {d} | Largura (m), textura argilosa: {a} | textura média: {b} | textura arenosa: {c}'
            for i, (d, a, b, c) in enumerate(dados, 1)))
    elif chave == '91-2018':
        i = linhas.index('ANEXO I')
        j = linhas.index('ANEXO II')
        modalidades = []
        for l in linhas[i+2:j]:
            if l.startswith('(inclusive'):
                modalidades[-1] += ' ' + l
            else:
                modalidades.append(l)
        tabela = ['### ANEXO I {#anexo1}', '', linhas[i+1], '']
        for n, l in enumerate(modalidades, 1):
            m = re.fullmatch(r'(.+?) ((?:Todos os técnicos|De acordo com o definido|Os técnicos designados).*)', l)
            assert m, l
            tabela.append(f'- **Anexo I, tabela 1, linha {n}** {{#anexo1_tab1_lin{n}}} Modalidade/tipologia: {m[1]} | Técnico habilitado: {sia.ligar(m[2], item["arquivo"], "portaria-iap", set())}')
        tabela += ['', '### ANEXO II {#anexo2}']
        grupo = None
        for l in linhas[j+1:]:
            if l in ('AGENTE PROFISSIONAL', 'AGENTE DE EXECUÇÃO', 'AGENTE DE APOIO'):
                grupo = 1 if grupo is None else grupo + 1
                n = 0
                tabela += ['', '#### ' + l, '']
            elif l != 'FUNCIONÁRIO (A) RG LOTAÇÃO':
                m = re.fullmatch(r'(.+) (\S+) (\S+)', l)
                assert m, l
                n += 1
                tabela.append(f'- **Anexo II, tabela {grupo}, linha {n}** {{#anexo2_tab{grupo}_lin{n}}} Funcionário(a): {m[1]} | RG: {m[2]} | Lotação: {m[3]}')
        s = artigos_finais(s, linhas, 13, ' – '.join(linhas[i-2:i]), '\n'.join(tabela) + '\n')
    elif chave == '97-2012':
        s, anexos = diretrizes_fauna(s, linhas, item)
    if chave in ('302-2013', '91-2018', '97-2012'):
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
    if chave in ('269-2014', '302-2013', '73-2017', '79-2018', '91-2018', '97-2012'):
        s = re.sub(r'^- \d+ parágrafo\(s\) sem marcador.*\n', '', s, flags=re.M)
    return s, anexos


def compilar(textos):
    alvo = 'portaria-iap-249-2013'
    autora = 'portaria-iap-55-2014'
    s = textos[alvo]
    t = textos[autora]
    s = campo(s, 'alterado_por', sia.fm_list([autora]))
    s = trocar(s, '\nfonte:', '\ntexto: compilado (atualizado até a Portaria IAP 55/2014)\nfonte:')
    remissao = f'[[{autora}#art11|art. 11 da Portaria IAP 55/2014]]'
    s = trocar(s, '###### Art. 5º {#art5}', '###### Art. 5º {#art5}\n\n'
               + f'Alterações: o {remissao} alterou este artigo sem publicar nova redação literal. '
               + 'A regra posterior atribui aos escritórios regionais a análise e a deliberação nos casos e condições que especifica.\n'
               + 'Tags: #redacao-alterada')
    s = trocar(s, '**Art. 5º, caput** {#art5_cpt} A análise e deliberação dos processos de realocação de Reserva Legal fora do próprio imóvel, deverão aguardar a edição do Decreto Federal que regulamentará o Programa de Regularização Ambiental - PRA ou outras normativas, mediante análise da Câmara Técnica Florestal.',
               f'**Art. 5º, caput** {{#art5_cpt}} *(Alterado pelo {remissao}. Ver o dispositivo alterador e os critérios da Portaria IAP 55/2014.)*')
    s = trocar(s, NOTAS, '## Histórico de alterações {#historico-alteracoes}\n\n'
               '| Norma | Dispositivo | Efeito |\n|---|---|---|\n'
               f'| {remissao} | Art. 5º, caput | Alteração sem nova redação literal. |\n\n' + NOTAS)
    s = nota(s, 'O texto anterior do art. 5º está na ficha do SIA. A Portaria 55/2014 não traz redação substitutiva entre aspas.')
    t = campo(t, 'altera', sia.fm_list([alvo]))
    t = trocar(t, 'artigo [[#art5|5º]] da [[portaria-iap-249-2013|Portaria 249 de 09 de setembro de 2013]].',
               '[[portaria-iap-249-2013#art5|artigo 5º da Portaria 249 de 09 de setembro de 2013]].')
    t = trocar(t, 'artigo [[#art6|6º]] da [[portaria-iap-249-2013|Portaria 249/13]]',
               '[[portaria-iap-249-2013#art6|artigo 6º da Portaria 249/13]]')
    t = nota(t, 'A numeração no SIA salta do art. 8º para o art. 10. O art. 11 altera o art. 5º da 249/2013 sem lhe dar nova redação literal.')
    textos[alvo], textos[autora] = s, t


def atualizar_consultas(textos):
    caminho = CONSULTAS / 'ambitos.json'
    original = caminho.read_text(encoding='utf-8')
    existentes = json.loads(original)['ambitos']
    linhas = []
    for slug, chave in LOTE.items():
        termos = DADOS[chave][1]
        if termos and slug not in existentes:
            linhas.append(f'  "{slug}": {json.dumps(termos.split(" | "))},')
    if linhas:
        marco = ' "ambitos": {\n'
        caminho.write_text(trocar(original, marco, marco + '\n'.join(linhas) + '\n'), encoding='utf-8')
    caminho = CONSULTAS / 'uso-normas.csv'
    with caminho.open(encoding='utf-8-sig', newline='') as f:
        existentes = {r[0] for r in csv.reader(f, delimiter=';') if r}
    with caminho.open('a', encoding='utf-8', newline='') as f:
        saida = csv.writer(f, delimiter=';', lineterminator='\n')
        for slug, s in textos.items():
            if slug not in existentes:
                saida.writerow([slug, ler(s, 'norma'), 'portaria', 'estadual', ler(s, 'situacao'),
                                json.loads(ler(s, 'ementa')), 'norma', DADOS[LOTE[slug]][1], 'incluída na conversão', ''])


def main():
    fila = sia.ler_fila()
    textos, anexos = {}, {}
    for item in fila:
        slug = item['arquivo']
        if slug in LOTE:
            textos[slug], diretrizes = revisar((RAIZ / 'normas' / (slug + '.md')).read_text(encoding='utf-8'), item)
            anexos.update(diretrizes)
    assert textos.keys() == LOTE.keys()
    compilar(textos)
    for slug, s in textos.items():
        corpo = s.split('\n---\n', 1)[1].split(NOTAS)[0]
        citadas = set(re.findall(r'\[\[([a-z0-9-]+)[#|\]]', corpo)) - {slug} - set(anexos)
        s = campo(s, 'cita', sia.fm_list(citadas))
        (RAIZ / 'normas' / (slug + '.md')).write_text(s, encoding='utf-8')
    for slug, s in anexos.items():
        (RAIZ / 'normas' / 'anexos' / (slug + '.md')).write_text(s, encoding='utf-8')
    atualizar_consultas(textos)
    for item in fila:
        if item['arquivo'] in ('portaria-iap-83-2013', 'portaria-iap-94-2012') and item['situacao'] == 'pendente' and item['fonte'] == 'sia':
            revogador = 'portaria-iap-302-2013' if item['arquivo'] == 'portaria-iap-83-2013' else 'portaria-iap-97-2012'
            item.update(situacao='descartada', lote='cx-002', responsavel='codex',
                        obs=(item['obs'] + ' Revogada por ' + revogador).strip())
    with open(sia.FILA, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fila[0], delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(fila)
    sia.marcar(set(LOTE), 'convertida', 'cx-002', responsavel='codex')


if __name__ == '__main__':
    main()
