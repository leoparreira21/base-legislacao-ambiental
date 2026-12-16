"""Revisão reaplicável das portarias IAP do cx-022."""
from cx_003 import bloco, diretriz, modelo, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_019 import historico
from cx_021 import linhas_fonte, listas
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
54-2009;apa plano-manejo unidade-conservacao;serra da esperanca | plano de manejo
54-2010;mineracao zoneamento;alto iguacu | zoneamento minerario
55-2002;;
55-2004;defeso pesca;piracema de 2004 | defeso
55-2009;biodiversidade;areas prioritarias | conservacao da biodiversidade
56-2008;avicultura licenciamento-ambiental;avicultura | licenciamento ambiental
57-2006;;comissao de sindicancia
57-2010;fiscalizacao;ilha do mel | pousada plancton
59-2009;licenciamento-ambiental;certidao ambiental | licenciamento ambiental
6-2019;fauna meliponicultura;meliponicultura | abelhas nativas | meliponario
60-2007;serflor;xaxim | serflor
60-2008;area-umida;areas umidas | entorno protetivo
60-2009;;
60-2019;licenciamento-ambiental;protocolo | sga | sia
61-2015;termo-compromisso;publicidade de termos de compromisso
62-2003;autorizacao-ambiental impacto-ambiental licenciamento-ambiental;licenciamento ambiental | impacto significativo
62-2005;produto-florestal-nao-madeireiro;pinhao | araucaria
62-2006;;comissao de sindicancia
63-2003;fiscalizacao;vistorias industriais | acidentes ambientais
63-2012;agrotoxico armazenamento-temporario licenciamento-ambiental;bhc | agrotoxicos proibidos | armazenamento temporario
"""
EMENTAS = {
    '57-2006': 'Acrescenta um membro à comissão de sindicância instituída pela Portaria IAP nº 53/2006.',
    '6-2019': 'Regulamenta a criação, o manejo, o cadastro, a fiscalização e o transporte de abelhas sociais nativas no Paraná.',
    '60-2009': 'Revoga os dispositivos e efeitos da Portaria IAP nº 154/2003.',
    '61-2015': 'Disciplina a divulgação dos termos de compromisso firmados e cumpridos perante o IAP.',
    '62-2003': 'Submete a emissão de licenças e autorizações de obras de significativo impacto à Diretoria competente e à assinatura da Presidência.',
    '62-2006': 'Amplia o objeto da sindicância instituída pela Portaria IAP nº 53/2006 e prorroga o prazo para o relatório final.',
    '63-2003': 'Determina a identificação e vistoria técnica das maiores indústrias da área de cada Escritório Regional.',
    '63-2012': 'Substitui o Anexo I da Portaria IAP nº 21/2012 e revoga a Portaria IAP nº 30/2012.',
}
PUBLICACAO = {
    '57-2010': ('2010-04-12', '8198', 28),
    '60-2019': ('2019-04-24', '10422', 69),
    '61-2015': ('2015-04-20', '9435', 50),
    '63-2012': ('2012-04-26', '8701', 194),
}
ALTERACAO = {
    '55-2004': '157-2003',
    '57-2006': '53-2006',
    '59-2009': '166-2008',
    '60-2007': '96-1996',
    '62-2006': '53-2006',
    '63-2012': '21-2012',
}
ANEXOS_PENDENTES = {
    '54-2009': 'Plano de Manejo da APA Estadual da Serra da Esperança',
    '54-2010': 'Zoneamento Ambiental Minerário da Região do Alto Iguaçu',
    '55-2009': 'ANEXO I — Mapeamento das áreas prioritárias para a biodiversidade',
    '6-2019': 'ANEXO I — Lista de espécies de abelhas sociais nativas para livre criação',
}


def anexos_avicultura(s, item, documentos):
    linhas = linhas_fonte(item)
    i = next(i for i, l in enumerate(linhas) if l.startswith('Os Projetos de instalações'))
    j = linhas.index('Em papel timbrado do Município')
    diretrizes, docs = diretriz(item, 3, 'Projetos de sistemas de controle de poluição ambiental',
                               linhas[i:j], 'Reúne informações cadastrais, memoriais e desenhos exigidos para projetos de controle de poluição na avicultura.',
                               'avicultura', 'licenciamento-ambiental')
    documentos.update(docs)
    ini, fim = linhas.index('ANEXO 5'), linhas.index('ANEXO 6 – A')
    anexos = (modelo(1, 'ANEXO 1', 'declaração de dispensa de licença ambiental') +
              modelo(2, 'ANEXO 2', 'cadastro de empreendimento') + diretrizes +
              modelo(4, 'ANEXO 4', 'certidão municipal de uso do solo') +
              bloco(5, 'ANEXO 5 — Fundamento legal', linhas[ini+1:fim]) +
              modelo(6, 'ANEXO 6', 'termo de responsabilidade IAP e integrador') +
              modelo('6a', 'ANEXO 6-A', 'termo de responsabilidade integrador e integrado') +
              modelo(7, 'ANEXO 7', 'relatório de vistoria'))
    s = separar_assinatura(s, '· ANEXO 1 DECLARAÇÃO', anexos)
    return re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)


def transcrever_alteracoes(s, linhas):
    alvo = BASE + '166-2008'
    inicio = next(i for i, l in enumerate(linhas) if l.startswith('Art. 2º -'))
    fim = next(i for i, l in enumerate(linhas) if l.startswith('Art. 2º. Esta'))
    trechos = [re.sub(r'^\.{3,}(?=d\. )', '', l) for l in linhas[inicio:fim]]
    saida = []
    alvos = ('art2', 'art3', 'art4')
    n = 0
    for l in trechos:
        if l.startswith('Art.'):
            a = alvos[n]
            n += 1
            saida.extend(['>', f'> **Nova redação do [[{alvo}#{a}]]** {{#art1_cpt_alt{n}}}'])
        saida.append('> ' + l)
    padrao = r'(?ms)^(###### Art\. 2º \{#art2\}\n).*?(?=^###### Art\. 2º \{#art2-dup2\})'
    s, total = re.subn(padrao, lambda _: '\n'.join(saida) + '\n\n', s)
    assert total == 1
    s = s.replace('art2-dup2}', 'art2}').replace('art2-dup2_cpt}', 'art2_cpt}').replace('art2_cpt-dup2}', 'art2_cpt}')
    s = re.sub(r'^- (?:Conferência automática do parser:|\d+ parágrafo\(s\) sem marcador).*\n', '', s, flags=re.M)
    return nota(s, 'As reticências delimitam os trechos omitidos na redação do ato alterador. O art. 2º próprio é a cláusula de vigência.')


def lista_locais(linhas):
    inicio = linhas.index('ANEXO I')
    registros = linhas[inicio+1:]
    registros[-1] = registros[-1].removesuffix('Ambiental do Paraná')
    return bloco(1, 'ANEXO I — Locais de armazenamento temporário', registros)


def revisar(chave, s, item, documentos):
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in PUBLICACAO:
        data, edicao, pagina = PUBLICACAO[chave]
        linha = re.search(r'^data_assinatura: .*$', s, re.M)[0]
        data_original = re.search(r'^data_publicacao: .*\n', s, re.M)
        if data_original:
            s = s.replace(data_original[0], '')
        s = trocar(s, linha, linha + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"')
        s = re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)
    if chave in ALTERACAO:
        s = efeito(s, 'altera', [BASE + ALTERACAO[chave]])
    if chave in ANEXOS_PENDENTES:
        s = acrescentar_anexos(s, pendente(1, ANEXOS_PENDENTES[chave]))
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave == '54-2009':
        s = listas(s, 'art4_cpt', 'Art. 4º, caput', ' · ')
        s = re.sub(r'^- 7 parágrafo.*\n', '', s, flags=re.M)
        s = nota(s, 'O segundo considerando menciona a APA de Guaratuba. O art. 1º aprova o Plano de Manejo da APA da Serra da Esperança.')
    elif chave == '55-2004':
        s = nota(s, 'O primeiro considerando registra 09/11/2003 como início do defeso. O art. 1º da Portaria 157/2003 registra 15/11/2003.')
    elif chave == '55-2009':
        s = re.sub(r' Continuação da Portaria n° 055/2009/IAP/GP fl02\.', '', s)
    elif chave == '56-2008':
        s = anexos_avicultura(s, item, documentos)
        s = listas(s, 'art4_cpt_ite1', 'Art. 4º, caput, item 1', ' · ')
        s = nota(s, 'O art. 22 remete ao § 4º do art. 225 da Constituição quanto à reparação de danos ambientais. A matéria é tratada no § 3º.')
    elif chave == '59-2009':
        s = transcrever_alteracoes(s, linhas_fonte(item))
    elif chave == '6-2019':
        s = re.sub(r'(?m)(^\*\*Assinaturas\*\* .*?) – Solicitar anexo l pelo e-mail:.*$', r'\1', s)
        s = s.replace('[[lei-federal-9605-2008|', '[[lei-federal-9605-1998|')
        s = s.replace('[[decreto-estadual-6514-2008|', '[[decreto-federal-6514-2008|')
        s = efeito(s, 'regulamenta', ['lei-estadual-19152-2017'])
        s = nota(s, 'O art. 14, § 3º, troca o ano da Lei 9.605 para 2008. O art. 18 informa corretamente 1998. O Decreto 6.514/2008 é federal. A ficha indica solicitar a lista de espécies ao setor de fauna do IAT.')
    elif chave == '60-2007':
        s = re.sub(r'(?m)(^\*\*Art\. 1º, caput\*\* .*?:) (Categoria 02\.07 .*?\.) (Categoria 03\.04 .*)$',
                   r'\1\n- **Art. 1º, caput, marcador 1** {#art1_cpt_mrc1} \2\n- **Art. 1º, caput, marcador 2** {#art1_cpt_mrc2} \3', s)
    elif chave == '61-2015':
        s = nota(s, 'Os arts. 1º e 2º não identificam o decreto citado nem o ato que contém o item 2.26. O art. 3º também não identifica as portarias atingidas.')
    elif chave == '63-2012':
        linhas = linhas_fonte(item)
        s = separar_final(s, 2, linhas[4:6], lista_locais(linhas))
        s = re.sub(r'^- (?:O texto cita anexo\(s\)|16 parágrafo\(s\) sem marcador).*\n', '', s, flags=re.M)
        s = nota(s, 'O Anexo I foi separado do art. 2º e das assinaturas. O Diário Oficial confirma a nova linha de Astorga. A ficha lineariza a relação de municípios, locais e endereços.')
    return s


def licenciamento(s, linhas):
    origem = BASE + '59-2009'
    if f'[[{origem}#art1]]' in s:
        return s
    certidao = next(l.split(' – ', 1)[1] for l in linhas if l.startswith('VIII – '))
    alinea = next(l[3:] for l in linhas if l.startswith('d. Certidão'))
    caput = next(l.removeprefix('Art. 4º. ').removesuffix(' (NR)') for l in linhas if l.startswith('Art. 4º.'))
    alinea = alinea.replace('Resolução CEMA 065/2008', '[[resolucao-cema-65-2008|Resolução CEMA 065/2008]]')
    alterados = {'art2_cpt_inc8': certidao, 'art3_cpt_inc2_alid': alinea, 'art3_cpt_inc3_alid': alinea,
                 'art3_cpt_inc4_alid': alinea, 'art4_cpt': caput}
    for a, texto in alterados.items():
        s, total = re.subn(rf'(?m)^(.*{{#{a}}} ).*$', lambda m: m[1] + texto + ' #redacao-alterada', s)
        assert total == 1
    for artigo in (2, 3, 4):
        linha = f'###### Art. {artigo}º {{#art{artigo}}}'
        s = trocar(s, linha, linha + f'\n\nAlterações: [[{origem}#art1]].')
    s = re.sub(r'^- A fila indica alterações pela.*\n', '', s, flags=re.M)
    s = nota(s, 'A Portaria 59/2009 apresenta nova redação para o art. 4º sem mencionar expressamente o parágrafo único. Conferir a subsistência desse parágrafo diante da nova exigência no caput.')
    return historico(s, origem, 'Art. 2º, VIII, art. 3º, II a IV, alínea d, e art. 4º', 'Revisão da certidão de débitos, da certidão municipal e da exigência de certidão negativa')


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
    for a, s in documentos.items():
        (pasta / 'anexos' / (a + '.md')).write_text(s, encoding='utf-8')
    for alvo, origem, artigo in (('31-2008', '56-2008', 'art26'), ('154-2003', '60-2009', 'art1'),
                                 ('30-2012', '63-2012', 'art2')):
        slug, autor = BASE + alvo, BASE + origem
        s = ler(slug)
        if f'[[{autor}#{artigo}]]' not in s:
            s = revogada(s, autor, artigo, 'Revogação expressa.')
        textos[slug] = s

    alvo, origem = BASE + '157-2003', BASE + '55-2004'
    s = ler(alvo)
    if origem not in s:
        s = efeito(s, 'alterado_por', [origem])
        linha = re.search(r'^\*\*Art\. 1º, caput\*\* .*$', s, re.M)[0]
        s = trocar(s, linha, linha.replace('29 de fevereiro', '31 de março') +
                   f' #redacao-alterada\n\n*(Prazo prorrogado pela [[{origem}#disposicao1]].)*')
        s = re.sub(r'^- O defeso do art\. 1º teve período determinado de 15/11/2003 a 29/02/2004\. ', '- ', s, flags=re.M)
        s = historico(s, origem, 'Art. 1º', 'Prorrogação do defeso até 31 de março de 2004')
        s = s.replace(f'[[{origem}#art1]]', f'[[{origem}#disposicao1]]')
    textos[alvo] = s

    alvo, origem = BASE + '166-2008', BASE + '59-2009'
    textos[alvo] = licenciamento(ler(alvo), linhas_fonte(fila[origem]))

    alvo, origem = BASE + '21-2012', BASE + '63-2012'
    s = ler(alvo)
    if origem not in s:
        s = efeito(s, 'alterado_por', [BASE + '30-2012', origem])
        s = trocar(s, 'texto: compilado (atualizado até portaria-iap-30-2012)', f'texto: compilado (atualizado até {origem})')
        anexo = lista_locais(linhas_fonte(fila[origem]))
        s, total = re.subn(r'(?ms)^### ANEXO I .*?(?=^## Relação)', lambda _: anexo +
                           f'#redacao-alterada *(Redação dada pelo art. 1º da [[{origem}#art1]].)*\n\n', s)
        assert total == 1
        s = trocar(s, '## Notas de transcrição',
                   f'| [[{origem}#art1]] | Anexo I | Nova substituição da lista de locais |\n\n## Notas de transcrição')
        s = s.replace(' |\n\n| [[portaria-iap-63-2012#art1]]', ' |\n| [[portaria-iap-63-2012#art1]]')
    textos[alvo] = s

    descartes = {BASE + a: BASE + b for a, b in (
        ('48-2002', '55-2002'), ('52-2002', '55-2002'), ('27-2008', '57-2010'), ('9-2008', '60-2008'))}
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-022',
               descartes, incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
