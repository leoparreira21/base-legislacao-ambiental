"""Revisão reaplicável das portarias IAP do cx-019."""
from cx_003 import bloco, diretriz, modelo, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
258-2013;aquicultura licenciamento-ambiental tanque-rede;aquicultura | tanque rede
259-1998;reposicao-florestal serflor;ordem de debito | formulario p
259-2014;aterro-sanitario automonitoramento;automonitoramento | aterro sanitario
262-2013;;
263-1998;icms-ecologico unidade-conservacao;icms ecologico | cadastro de unidades de conservacao
265-2011;autorizacao-ambiental;pato branco | suspensao de autorizacao
265-2014;laboratorio;ensaio ambiental | cadastramento de laboratorio
266-2014;semente viveiro;doacao de muda | muda florestal | viveiro
27-2017;;estrutura do iap | assessoria tecnica
279-2013;licenciamento-ambiental;camara tecnica | autorizacao ambiental
28-2003;licenciamento-ambiental;pequena central hidreletrica | pch
28-2008;fertilizante licenciamento-ambiental;armazenamento de fertilizantes | paranagua | antonina
280-2013;;
281-2019;;
29-2006;balneabilidade pesca;reservatorio de alagados | banho | pesca
299-2013;fauna licenciamento-ambiental;fauna silvestre | criadouro | cetas | zoologico
30-2007;licenciamento-ambiental maricultura;maricultura | aquicultura
30-2008;plantio-florestal;producao de cavacos | plantio de exoticas
30-2012;agrotoxico armazenamento-temporario;bhc | armazenamento temporario
303-2019;licenciamento-ambiental;parecer tecnico | decisao administrativa
"""
DATAS = {
    '258-2013': ('2013-09-23', 9049, 28),
    '262-2013': ('2013-10-02', 9056, 77),
    '265-2014': ('2014-12-05', 9348, 52),
    '279-2013': ('2013-10-29', 9075, 62),
    '280-2013': ('2013-10-28', 9074, 93),
    '281-2019': ('2019-11-28', 10573, 75),
    '299-2013': ('2013-11-21', 9090, 41),
    '303-2019': ('2019-12-12', 10583, 115),
}
EMENTAS = {
    '262-2013': 'Revoga os efeitos da Portaria IAP nº 75/2013.',
    '266-2014': 'Estabelece regras para doação de mudas produzidas nos viveiros florestais do IAP.',
    '27-2017': 'Revoga a alínea relativa à Assessoria Técnica no Anexo Único da Portaria IAP nº 171/2016.',
    '280-2013': 'Acrescenta parágrafo à Portaria IAP nº 187/2013.',
    '30-2012': 'Substitui o Anexo I da Portaria IAP nº 21/2012, sobre locais de armazenamento temporário de agrotóxicos proibidos.',
    '303-2019': 'Disciplina as atribuições das diretorias e chefias regionais nos processos de licenciamento ambiental.',
}

DIRETRIZES = {
    '3': ('Relatório Ambiental Prévio', 'Orienta a elaboração do RAP com informações sobre o empreendimento, sua localização e os impactos ambientais.'),
    '4': ('Plano de Controle Ambiental', 'Descreve as informações do empreendimento e as medidas de controle ambiental que integram o PCA.'),
    '5A': ('Projeto técnico de criadouros', 'Reúne requisitos do projeto técnico e exigências específicas para as finalidades de criação indicadas.'),
    '5B': ('Projeto técnico de centros de triagem ou reabilitação', 'Organiza os requisitos do projeto técnico e a comprovação de recursos para implantação e manutenção.'),
    '5C': ('Projeto técnico de mantenedouros', 'Aponta os requisitos para o projeto técnico de mantenedouro de fauna silvestre.'),
    '5D': ('Projeto técnico de jardins zoológicos', 'Aponta os requisitos para o projeto técnico de jardim zoológico.'),
    '5E': ('Projeto técnico de estabelecimentos comerciais', 'Aponta os requisitos para o projeto técnico de estabelecimento comercial de fauna.'),
    '5F': ('Projeto técnico de abatedouros e frigoríficos', 'Aponta os requisitos para o projeto técnico de abatedouros e frigoríficos de fauna.'),
}


def anexos_fauna(s, item, linhas):
    indice = linhas.index('ANEXOS')
    assinatura = linhas.index('Luiz Tarcisio Mossato Pinto', indice)
    titulo_anexos = assinatura + 2
    pontos = [('1', titulo_anexos + 1)]
    for i, l in enumerate(linhas[titulo_anexos+2:], titulo_anexos+2):
        m = re.match(r'^ANEXO (10|5[A-F]|[2-489]|[67])(?!\d)', l)
        if m:
            pontos.append((m[1], i))
    assert [n for n, _ in pontos] == ['1', '2', '3', '4', '5A', '5B', '5C', '5D', '5E', '5F', '6', '7', '8', '9', '10']
    nomes_modelos = {'1': 'Cadastro de empreendimento de fauna', '2': 'Certidão municipal de uso do solo',
                     '6': 'Requerimento de transporte de fauna', '10': 'Requerimento de captura, coleta e transporte'}
    anexos = []
    docs = {}
    for (n, inicio), (_, fim) in zip(pontos, pontos[1:] + [('', len(linhas))]):
        if n in DIRETRIZES:
            titulo, resumo = DIRETRIZES[n]
            secao, folhas = diretriz(item, n.lower(), titulo, linhas[inicio:fim], resumo,
                                     'fauna', 'licenciamento-ambiental')
            anexos.append(secao)
            docs.update(folhas)
        elif n in nomes_modelos:
            anexos.append(modelo(n, f'ANEXO {n}', nomes_modelos[n]))
        elif n == '9':
            anexos.append(pendente(n, 'ANEXO 9 — Guia resumido de licenciamento'))
        else:
            titulo = 'Espécies para criação com finalidade de abate' if n == '7' else 'Espécies consideradas perigosas'
            anexos.append(bloco(n, f'ANEXO {n} — {titulo}', linhas[inicio+1:fim]))
    cab = re.search(r'(?m)^\*\*Art\. 39, caput\*\* \{#art39_cpt\} .*? ANEXOS', s)
    assert cab
    com_indice = bloco('indice', 'Relação de anexos na ficha', linhas[indice+1:assinatura])
    s = s[:cab.start()] + cab[0].removesuffix(' ANEXOS') + '\n\n---\n\n'
    s += '**Assinaturas** {#assinaturas} ' + ' – '.join(linhas[assinatura:titulo_anexos]) + '\n\n'
    return s, com_indice + ''.join(anexos), docs


def revisar(chave, s, item, tags, anexos):
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in DATAS:
        data, edicao, pagina = DATAS[chave]
        s = re.sub(r'(?m)^(?:data_publicacao|publicacao):.*\n', '', s)
        s = re.sub(r'^(data_assinatura: [^\n]+)$',
                   lambda m: m[0] + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"',
                   s, count=1, flags=re.M)
    if re.search(r'disposiç[õo]es em contr[áa]rio|disposiç[õo]es contr[áa]rias', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave in ('263-1998', '265-2014', '299-2013', '30-2012'):
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
    if chave == '259-1998':
        s = acrescentar_anexos(s, pendente(1, 'Formulário P — Ordem de débito'))
        s = nota(s, 'A ficha informa indisponibilidade do formulário.')
    elif chave == '263-1998':
        s = campo(s, 'data_assinatura', '1998-12-28')
        s = trocar(s, 'de 18 de dezembro de 1998 {#portaria-iap-263-1998}', 'de 28 de dezembro de 1998 {#portaria-iap-263-1998}')
        pontos = [i for i, l in enumerate(linhas) if re.fullmatch('ANEXO (I|II|III|IV)', l)]
        assert len(pontos) == 4
        titulos = ('ANEXO I — Categorias de manejo', 'ANEXO II — Conceitos de cálculo',
                   'ANEXO III — Fatores básicos e escores', 'ANEXO IV — Conservação no entorno')
        quadros = ''.join(bloco(n, t, linhas[i+1:j]) for n, (t, i, j) in enumerate(
            zip(titulos, pontos, pontos[1:] + [len(linhas)]), 1))
        s = separar_assinatura(s, 'ANEXO I', quadros)
        s = re.sub(r'(?m)^(?:data_publicacao|publicacao):.*\n', '', s)
        s = nota(s, 'A epígrafe indica 28/12/1998, o cadastro informa 18/12/1998 e o fecho traz 19/12/1997. A data da epígrafe foi usada no título. O número da edição está zerado. Os anexos foram separados, com fórmulas e células linearizadas. Conferir a publicação e a relação com a Portaria 134/1997, de texto semelhante.')
    elif chave == '265-2014':
        i, j = [linhas.index(r) for r in ('ANEXO I', 'ANEXO II')]
        anexos_modelos = modelo(1, 'ANEXO I', 'requerimento de cadastramento de laboratório')
        anexos_modelos += modelo(2, 'ANEXO II', 'formulário para cadastramento de laboratórios')
        assert i < j
        s = separar_final(s, 3, linhas[i-2:i], anexos_modelos)
        s = nota(s, 'Os anexos são modelos de preenchimento. O endereço “Curitiba - Paraná” pertence ao primeiro formulário.')
    elif chave == '27-2017':
        s = nota(s, 'A revogação recai sobre a alínea b do nível de assessoramento, item II do Anexo Único da 171/2016.')
    elif chave in ('279-2013', '28-2003'):
        if chave == '279-2013':
            s = trocar(s, '[[resolucao-sema-65-2008|', '[[resolucao-cema-65-2008|')
            s = nota(s, 'A ficha cita “Resolução SEMA 065/2008”. A remissão de licenciamento aponta à Resolução CEMA nº 65/2008, com a grafia da ficha preservada.')
        revogadores = ('105-2015',) if chave == '279-2013' else ('52-2003', '67-2003')
        referencias = ' e '.join(f'[[{BASE}{n}]]' for n in revogadores)
        s = re.sub(r'(?m)^(> \*\*Ementa[^\n]*\n)',
                   lambda m: m[0] + f'\n> **Situação:** Revogada por {referencias}, conforme a ficha do SIA.\n', s, count=1)
    elif chave == '28-2008':
        s = nota(s, 'A Portaria IAP 251/2010 volta a disciplinar o armazenamento de fertilizantes nos mesmos portos. Conferir qual norma se aplica a cada período.')
    elif chave == '280-2013':
        s = efeito(s, 'altera', [BASE + '187-2013'])
    elif chave == '299-2013':
        indice = s.index('## Relação com outras normas')
        fim = s[indice:]
        cab, secao, docs = anexos_fauna(s, item, linhas)
        s = cab + '\n' + secao + fim
        anexos.update(docs)
        s = nota(s, 'O índice e os anexos foram separados do art. 39. A ficha traz apenas o rótulo do guia do Anexo 9. Algumas listas de espécies e campos de formulários vêm sem separação de células.')
    elif chave == '30-2007':
        s = nota(s, 'O art. 1º contém sublistas por modalidade de licença. As letras se repetem na ficha e foram mantidas com IDs distintos.')
    elif chave == '30-2012':
        s = efeito(s, 'altera', [BASE + '21-2012'])
        i = linhas.index('ANEXO I')
        s = separar_assinatura(s, linhas[i], bloco(1, 'ANEXO I — Locais de armazenamento temporário', linhas[i+1:]))
        s = nota(s, 'O anexo substitui por inteiro a lista de locais da Portaria 21/2012. Município, local e endereço foram linearizados na ficha.')
    if chave in ('263-1998', '265-2014', '299-2013'):
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
    return s


def historico(s, autor, dispositivo, mudanca):
    s = trocar(s, 'alterado_por: ', f'texto: compilado (atualizado até {autor})\nalterado_por: ')
    tabela = ('## Histórico de alterações {#historico-alteracoes}\n\n'
              '| Norma | Dispositivo | Alteração |\n|---|---|---|\n'
              f'| [[{autor}#art1]] | {dispositivo} | {mudanca} |\n\n')
    return trocar(s, '## Notas de transcrição', tabela + '## Notas de transcrição')


def compilar(textos):
    for chave, autor, artigo in (('302-2013', '266-2014', 'art17'), ('91-2018', '303-2019', 'art9')):
        alvo, origem = BASE + chave, BASE + autor
        s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
        if f'[[{origem}#{artigo}]]' not in s:
            s = revogada(s, origem, artigo, 'Revogação expressa.')
        textos[alvo] = s

    alvo = BASE + '171-2016'
    autor = BASE + '27-2017'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    if f'[[{autor}#art1]]' not in s:
        s = efeito(s, 'alterado_por', [autor])
        s = trocar(s, '{#anexo1_lin7} b) Assessoria Técnica ATE',
                   f'{{#anexo1_lin7}} #revogado *(Revogado pelo art. 1º da [[{autor}#art1]].)*')
        s = historico(s, autor, 'Anexo Único, item II, alínea b', 'Revogação da Assessoria Técnica')
    textos[alvo] = s

    alvo = BASE + '21-2012'
    autor = BASE + '30-2012'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    if f'[[{autor}#art1]]' not in s:
        s = efeito(s, 'alterado_por', [autor])
        _, novo_anexo = textos[autor].split('### ANEXO I', 1)
        novo_anexo = '### ANEXO I' + novo_anexo.split('## Relação', 1)[0]
        novo_anexo += f'#redacao-alterada *(Redação dada pelo art. 1º da [[{autor}#art1]].)*\n\n'
        s = re.sub(r'(?ms)^### ANEXO I — Locais.*?(?=^## Relação)',
                   lambda _: novo_anexo, s, count=1)
        s = historico(s, autor, 'Anexo I', 'Substituição da lista de locais de armazenamento temporário')
    textos[alvo] = s


def main():
    dados = {r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos, anexos = {}, {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(chave, s, fila[a], tags, anexos)
    compilar(textos)
    for a, s in anexos.items():
        (RAIZ / 'normas' / 'anexos' / (a + '.md')).write_text(s, encoding='utf-8')
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-019',
               {BASE + a: BASE + r for a, r in (
                   ('19-2006', '259-2014'), ('75-2013', '262-2013'),
                   ('217-2011', '279-2013'), ('89-2011', '279-2013'), ('262-2019', '281-2019'))},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
