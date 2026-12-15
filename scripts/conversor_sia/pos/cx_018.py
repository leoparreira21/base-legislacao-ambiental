"""Revisão reaplicável das portarias IAP do cx-018."""
from cx_003 import bloco, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
239-2010;cana-de-acucar vinhaca;vinhaca | lagoa de armazenamento | impermeabilizacao
24-2003;estudo-impacto-ambiental licenciamento-ambiental;procuradoria juridica | impacto significativo
240-2010;unidade-conservacao zona-amortecimento;parque estadual lago azul | zona de amortecimento
242-2004;unidade-conservacao voluntariado;cadastro de voluntario | termo de adesao
242-2013;licenciamento-ambiental;grupo de trabalho | licenciamento
243-2015;;errata | guarapuava
244-1998;reposicao-florestal serflor;palmito | palmacea | indice de conversao
244-2008;balneabilidade pesca;foz do areia | banho | pesca
244-2015;;
245-1998;autorizacao-florestal serflor;palmito in natura | lacre de controle
246-2011;fiscalizacao;manual de fiscalizacao ambiental
247-2015;;
248-2011;licenca-operacao;calcario calponta | suspensao de licenca
25-2013;agrotoxico armazenamento-temporario licenciamento-ambiental;bhc | armazenamento temporario
25-2019;pesca;rio piquiri | pesca
251-2010;fertilizante licenciamento-ambiental;armazenamento de fertilizantes | paranagua | antonina
252-1998;manejo-florestal reposicao-florestal serflor;credito adiantado | formulario s
256-2014;divida-ativa;controle de legalidade | inscricao em divida ativa
257-2016;divida-ativa multa;guia de recolhimento | multa ambiental | parcelamento
258-1998;materia-prima-florestal reposicao-florestal;selo de transporte | materia prima florestal
"""
EMENTAS = {
    '242-2013': 'Cria o Grupo de Trabalho em Cavernas para apoiar o licenciamento e revoga a Portaria IAP nº 186/2013.',
    '243-2015': 'Retifica a Portaria IAP nº 206/2015 quanto ao requerente e à composição da equipe.',
    '244-1998': 'Estabelece índices de conversão dos volumes de matéria-prima florestal de palmáceas para lançamento de débitos em árvores.',
    '244-2015': 'Torna sem efeito a Portaria IAP nº 222/2015.',
    '245-1998': 'Cria o Lacre de Controle de Qualidade Ambiental para controle da origem do palmito comercializado in natura.',
    '247-2015': 'Torna sem efeito a Portaria IAP nº 223/2015.',
    '25-2013': 'Disciplina o licenciamento do acondicionamento, da movimentação, do transporte e do armazenamento temporário de BHC e de outros agrotóxicos proibidos.',
    '256-2014': 'Reestrutura a Comissão de Controle de Legalidade da Inscrição em Dívida Ativa.',
}

EDICOES = {
    '242-2013': ('2013-08-30', 9033, 80),
    '25-2013': ('2013-01-23', 8883, 100),
    '25-2019': ('2019-02-22', 10382, 38),
}


def revisar(chave, s, item, tags):
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in EDICOES:
        data, edicao, pagina = EDICOES[chave]
        s = re.sub(r'^(data_assinatura: [^\n]+)$',
                   lambda m: m[0] + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"',
                   s, count=1, flags=re.M)
    if re.search(r'disposiç[õo]es em contr[áa]rio|disposiç[õo]es contr[áa]rias', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave in ('242-2004', '25-2013'):
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
    if chave == '240-2010':
        s = acrescentar_anexos(s, pendente(1, 'ANEXO — Mapa da zona de amortecimento do Parque Estadual Lago Azul'))
        s = nota(s, 'O mapa citado no art. 1º não consta da ficha. O art. 2º integra o novo perímetro ao plano de manejo.')
    elif chave == '242-2004':
        i = linhas.index('ANEXO I')
        j = linhas.index('ANEXO II', i+1)
        a = bloco(1, 'ANEXO I — Cadastro de voluntário', linhas[i-4:j])
        a += bloco(2, 'ANEXO II — Termo de adesão', linhas[j+1:])
        s = separar_assinatura(s, linhas[i-4], a)
        s = nota(s, 'O cadastro e o termo de adesão foram separados da assinatura. A Portaria IAP 224/2004 trata do mesmo programa. Conferir a relação entre os dois atos.')
    elif chave == '242-2013':
        s = re.sub(r'(?m)^(> \*\*Ementa[^\n]*\n)',
                   r'\1\n> **Situação:** Revogada por [[portaria-iap-141-2018]], segundo a ficha do SIA.\n', s, count=1)
    elif chave == '243-2015':
        s = efeito(s, 'altera', [BASE + '206-2015'])
    elif chave in ('244-2015', '247-2015'):
        alvo = '222-2015' if chave == '244-2015' else '223-2015'
        s = efeito(s, 'revoga', [BASE + alvo])
        if chave == '244-2015':
            s = nota(s, 'O art. 2º aparece duas vezes na ficha. Grafia da numeração mantida.')
    elif chave == '245-1998':
        s = acrescentar_anexos(s, pendente(1, 'ANEXO I — Modelo de lacre LCQA in natura'))
        s = nota(s, 'O modelo do lacre não aparece na ficha. O art. 5º indica vigência em 01/01/1999.')
    elif chave == '246-2011':
        s = acrescentar_anexos(s, pendente(1, 'Manual de Fiscalização Ambiental — versão 2011'))
        s = nota(s, 'O SIA reproduz o ato de aprovação sem o manual.')
    elif chave == '25-2013':
        i = linhas.index('ANEXO I')
        s = separar_assinatura(s, linhas[i], bloco(1, 'ANEXO I — Locais de armazenamento temporário', linhas[i+1:]))
        s = note_armazenamento(s)
    elif chave == '25-2019':
        s = trocar(s, '[[decreto-estadual-6514-2008|', '[[decreto-federal-6514-2008|')
    elif chave == '252-1998':
        s = separar_assinatura(s, 'ANEXO I', pendente(1, 'ANEXO I — Formulário S'))
        s = nota(s, 'A própria ficha informa que o formulário não foi disponibilizado.')
    elif chave == '256-2014':
        s = campo(s, 'data_publicacao', '2014-11-27')
        s = nota(s, 'A ficha informa 26/11/2014, mas o Diário Oficial nº 9342 traz o ato em 27/11/2014, na p. 74.')
    if chave in ('242-2004', '25-2013'):
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
    return s


def note_armazenamento(s):
    return nota(s, 'O art. 4º limita a revogação da Portaria IAP 136/2011 ao armazenamento temporário dos produtos tratados no ato. O Anexo I conserva a ordem das linhas linearizadas da ficha.')


def main():
    dados = {r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos = {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(chave, s, fila[a], tags)
    alvo = BASE + '136-2005'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    autor = BASE + '257-2016'
    if f'[[{autor}#art10]]' not in s:
        s = revogada(s, autor, 'art10', 'Revogação expressa.')
    textos[alvo] = s
    alvo = BASE + '136-2011'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    autor = BASE + '25-2013'
    if f'[[{autor}#art4]]' not in s:
        anteriores = set(re.findall(r'\[\[([a-z0-9-]+)', re.search(r'^alterado_por: .*$', s, re.M)[0]))
        s = efeito(s, 'alterado_por', anteriores | {autor})
        s = trocar(s, '###### Art. 2º',
                   f'*(O art. 4º da [[{autor}#art4]] reiterou a revogação restrita ao armazenamento temporário dos produtos abrangidos pelo ato.)*\n\n###### Art. 2º')
    textos[alvo] = s
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-018',
               {BASE + a: BASE + r for a, r in (
                   ('222-2015', '244-2015'), ('223-2015', '247-2015'), ('198-2008', '256-2014'))},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
