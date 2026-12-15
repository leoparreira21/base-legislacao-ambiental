"""Revisão reaplicável das portarias IAP do cx-009."""
from cx_003 import pendente
from cx_007 import marcadores
from cx_008 import acrescentar_anexos
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
120-1996;reposicao-florestal serflor;vinculacao de reflorestamento | formulario i
120-2003;pesca;rio da santa | rio sao joao | vazamento de oleo
120-2004;avaliacao-ambiental-estrategica licenciamento-ambiental;hidreletrica | bacia hidrografica | avaliacao ambiental estrategica
121-2007;arborizacao-urbana especie-exotica supressao-vegetacao;arvore exotica | perimetro urbano
122-2017;;ilha do mel | camara tecnica
123-2010;residuo-solido aterro-sanitario;aterro da cachimba | regiao metropolitana de curitiba | residuo solido urbano
123-2019;;
124-2001;pesca;arroio saldanha | rio barigui | vazamento de oleo
124-2004;licenciamento-ambiental posto-combustivel;posto de combustivel | sistema retalhista de combustiveis
126-2017;;ilha do mel | camara tecnica
127-2008;anuencia licenciamento-ambiental;anuencia do credor | hipoteca
127-2019;;tapira | convenio
128-2006;queimada;uso do fogo | pratica silvo pastoril
13-2004;;ilha do mel | fogos de artificio
130-2019;;
131-2003;pesca;reservatorio de alagados | pesca | banho
132-2004;;ilha do mel | plano de uso | reforma e construcao
132-2015;;
"""
EDICOES = {
    '123-2019': ('2019-06-05', 10451, 51),
    '130-2019': ('2019-06-25', 10463, 73),
    '132-2015': ('2015-07-17', 9495, 38),
}
EMENTAS = {
    '122-2017': 'Inclui membro na Câmara Técnica referente à Ilha do Mel, instituída pela Portaria IAP nº 72/2017.',
    '123-2010': 'Autoriza excepcionalmente a destinação final de resíduos sólidos urbanos da Região Metropolitana de Curitiba, condicionada aos requisitos que estabelece.',
    '123-2019': 'Revoga os efeitos da Portaria IAP nº 235, de 19 de dezembro de 2017.',
    '126-2017': 'Republica a Portaria IAP nº 122, de 6 de julho de 2017, para corrigir erro de publicação.',
}


def revisar(chave, s, tags):
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in EDICOES:
        data, edicao, pagina = EDICOES[chave]
        s = re.sub(r'^(data_assinatura: [^\n]+)$',
                   lambda m: m[0] + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"',
                   s, count=1, flags=re.M)
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave in ('120-1996', '132-2004'):
        s = re.sub(r'(?m)^(?:data_publicacao|publicacao):.*\n', '', s)
        s = nota(s, 'O cabeçalho da ficha traz campos de edição e dia zerados. A publicação requer conferência.')
    if chave == '120-1996':
        s = acrescentar_anexos(s, pendente(1, 'ANEXO I — Formulário I'))
        s = nota(s, 'O SIA informa que as duas imagens da publicação não foram disponibilizadas.')
    elif chave == '120-2003':
        s = nota(s, 'As proibições do art. 1º abrangem apenas o período de 25/07 a 01/08 de 2003.')
    elif chave == '120-2004':
        s = campo(s, 'data_publicacao', '2004-05-27')
        s = re.sub(r'(?m)^(> \*\*Ementa[^\n]*\n)', r'\1\n> **Situação:** A ficha do SIA marca o ato como revogado e não identifica o revogador.\n', s, count=1)
        s = nota(s, 'A indicação textual do DIOE nº 6738 é de 27/05/2004. A disposição final declara efeitos a partir de 01/05/2004, antes da assinatura e da publicação.')
    elif chave == '121-2007':
        s = marcadores(s, 'art3_cpt', ' - ', 4)
    elif chave == '122-2017':
        s = efeito(s, 'alterado_por', [BASE + '126-2017'])
        s = campo(s, 'data_publicacao', '2017-07-12')
        s = trocar(s, 'data_publicacao: 2017-07-12', 'data_publicacao: 2017-07-12\n'
                   'publicacao: "Republicação no Diário Oficial nº 9984, p. 40"')
        s = nota(s, 'O texto da ficha coincide com a republicação do art. 1º da [[portaria-iap-126-2017#art1]]. A publicação de 07/07/2017 saiu com o conteúdo da Portaria 121/2017, segundo a republicação.')
    elif chave == '123-2010':
        s = re.sub(r'(?m)^- (\*\*Art\. 1º, caput), alínea ("[a-k]"\*\* \{#art1_cpt_)', r'  - \1, item 3, alínea \2ite3_', s)
        s = nota(s, 'O art. 4º fixa validade de 12 meses, prorrogável em caso de persistência da emergência. Conferir se houve prorrogação. A ficha usa 187/2009 como número no cabeçalho de continuação.')
    elif chave == '127-2019':
        s = efeito(s, 'altera', [BASE + '96-2019'])
        s = nota(s, 'A retificação corrige o número do convênio para 013/2018. O ato retificado está fora da base.')
    return s


def main():
    dados = {r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    textos = {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(chave, s, tags)
    alvo = BASE + '117-2003'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    anterior = 'Revogada por [[portaria-iap-124-2004]]. Revogação indicada na ficha do SIA.'
    novo = 'Revogada por [[portaria-iap-124-2004#art5]], com cessação de efeitos a partir de 1º de janeiro de 2004.'
    textos[alvo] = trocar(s, anterior, novo) if anterior in s else s
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-009',
               {BASE + '235-2017': BASE + '123-2019', BASE + '123-2015': BASE + '132-2015'},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
