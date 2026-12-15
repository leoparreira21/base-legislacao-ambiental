"""Revisão reaplicável das portarias IAP do cx-014."""
from cx_003 import bloco, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos, lista
from cx_012 import separar_final
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
186-2016;conselho-consultivo unidade-conservacao;parque estadual mata sao francisco | conselho consultivo
187-2007;compensacao-ambiental licenciamento-ambiental;medida mitigadora | compensacao ambiental
187-2009;aterro-sanitario residuo-solido-urbano;aterro da cachimba | regiao metropolitana de curitiba | residuo solido urbano
187-2015;fiscalizacao;boletim de ocorrencia | dano ambiental | competencia
188-2005;autorizacao-florestal supressao-vegetacao;estagio inicial | corte isolado | vegetacao nativa
188-2007;;representacao | reuniao | seminario
19-2008;autorizacao-florestal;producao de cavacos | transporte de cavacos
190-2006;pesca;baia de guaratuba | pesca com rede | caceio
190-2008;defeso pesca;piracema | defeso
192-2005;especie-exotica unidade-conservacao;especie exotica invasora | controle de vegetacao
192-2007;estudo-impacto-ambiental licenciamento-ambiental;licenciamento estrategico | procuradoria juridica
193-2008;reserva-legal;cadastro de profissionais | sisleg | crea-pr
194-1999;divida-ativa multa;divida ativa | cobranca judicial
194-2004;licenciamento-ambiental reservatorio zoneamento;chavantes | zoneamento de reservatorio
194-2006;autorizacao-florestal manejo-florestal supressao-vegetacao;camara tecnica florestal | autorizacao florestal
194-2014;transporte-residuos;essencis | suspensao de autorizacao
194-2016;agrotoxico armazenamento-temporario destinacao-final licenciamento-ambiental;bhc | agrotoxico proibido | armazenamento temporario
195-2011;autorizacao-florestal manejo-florestal;bracatinga | manejo de bracatinga
"""
EMENTAS = {
    '187-2015': 'Dispõe sobre o encaminhamento de boletins de ocorrência de dano ambiental segundo a competência dos órgãos ambientais.',
    '190-2006': 'Proíbe a pesca com redes na Baía de Guaratuba e estabelece exceção para a pesca profissional de caceio.',
    '190-2008': 'Fixa o defeso da piracema de 1º de novembro de 2008 a 28 de fevereiro de 2009 nas águas de domínio estadual e disciplina as exceções.',
    '194-2014': 'Suspende autorizações de transporte de resíduos e anula licenças relacionadas à área de ampliação da Essencis.',
    '194-2016': 'Disciplina o licenciamento do armazenamento temporário e do transporte de BHC e de outros agrotóxicos proibidos no âmbito do termo de cooperação.',
}
EDICOES = {
    '186-2016': ('2016-09-26', 9789, 43),
    '194-2016': ('2016-10-14', 9802, 143),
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
    if chave in ('194-1999', '194-2004'):
        s = re.sub(r'(?m)^(?:data_publicacao|publicacao):.*\n', '', s)
        s = nota(s, 'O cabeçalho tem dia e número de edição zerados. A data de publicação requer conferência.')
    if chave in ('190-2006', '194-2006', '194-2016'):
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
    if chave == '187-2009':
        s = re.sub(r'(?m)^- (\*\*Art\. 1º, caput), alínea ("[a-k]"\*\* \{#art1_cpt_)', r'  - \1, item 3, alínea \2ite3_', s)
        s = nota(s, 'O art. 4º fixou validade de 12 meses, prorrogável. A Portaria IAP 123/2010 trata da mesma situação emergencial e tem texto semelhante. Conferir eventual prorrogação ou substituição.')
    elif chave == '187-2015':
        s = trocar(s, '[[decreto-estadual-8437-2015|', '[[decreto-federal-8437-2015|')
    elif chave == '188-2005':
        s = nota(s, 'No art. 2º, o inciso II aparece depois do parágrafo segundo. A ordem da ficha foi mantida para conferência.')
    elif chave == '190-2006':
        s = lista(s, 'art1_par2', [l for l in linhas if l.startswith('Ponto ')])
        s = separar_assinatura(s, 'ANEXO I', pendente(1, 'ANEXO I — Mapa da linha delimitadora'))
        s = nota(s, 'O SIA mostra o título do mapa sem a imagem. Conferir o alcance das Portarias 110/2007 e 115/2007 sobre este ato.')
    elif chave == '190-2008':
        s = nota(s, 'O preâmbulo traz “2007no”, junção da data e do início da expressão “no uso”. O período do defeso está delimitado no art. 1º.')
    elif chave == '192-2005':
        s = trocar(s, '[[decreto-estadual-4339-2002|', '[[decreto-federal-4339-2002|')
    elif chave == '194-2004':
        titulos = ('Quadro de usos', 'Parâmetros de ocupação', 'Mapa das zonas')
        s = acrescentar_anexos(s, ''.join(pendente(n, f'ANEXO {r} — {t}') for n, (r, t) in enumerate(
            zip(('I', 'II', 'III'), titulos), 1)))
        s = nota(s, 'A ficha cita os anexos no art. 2º, sem reproduzir os quadros ou o mapa.')
    elif chave == '194-2006':
        i = next(i for i, l in enumerate(linhas) if l.startswith('Art. 3º'))
        j = next(j for j, l in enumerate(linhas) if l.startswith('Art. 4º'))
        integrantes = [l for l in linhas[i+1:j] if not l.startswith(('Continuação', 'Parágrafo'))]
        s = lista(s, 'art3_cpt', integrantes)
        s = nota(s, 'A disciplina da Câmara Técnica Florestal é semelhante à da Portaria IAP 118/2004, com mudança de critérios e de composição. Conferir o alcance da cláusula genérica sobre o ato anterior.')
    elif chave == '194-2014':
        s = campo(s, 'data_assinatura', '2014-09-04')
        s = re.sub(r'(?m)^data_publicacao:.*\n', '', s)
        s = trocar(s, 'de 4 de julho de 2014 {#portaria-iap-194-2014}', 'de 4 de setembro de 2014 {#portaria-iap-194-2014}')
        s = nota(s, 'O título do ato informa 04/09/2014. O cadastro tem datas de assinatura e publicação em julho de 2014. A publicação requer conferência.')
    elif chave == '194-2016':
        i = linhas.index('ANEXO I:')
        s = separar_final(s, 4, linhas[i-2:i], bloco(1, 'ANEXO I — Locais de armazenamento temporário', linhas[i+1:]))
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
        s = nota(s, 'A revogação da Portaria IAP 35/2016 limita-se ao armazenamento temporário dos produtos tratados no ato. Compilar essa restrição quando a norma alterada for incluída.')
    elif chave == '195-2011':
        s = efeito(s, 'altera', [BASE + '108-2007'])
        s = nota(s, 'O RAF passou a ser o formulário obrigatório para novos requerimentos. Conferir o modelo administrativo referido no art. 1º.')
    return s


def main():
    dados = {r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos = {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(chave, s, fila[a], tags)
    alvo = BASE + '186-2006'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    autor = BASE + '190-2006'
    if f'[[{autor}#art2]]' not in s:
        s = revogada(s, autor, 'art2', 'Revogação expressa.')
    textos[alvo] = s
    alvo = BASE + '108-2007'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    autor = BASE + '195-2011'
    if f'[[{autor}#art1]]' not in s:
        s = efeito(s, 'alterado_por', [autor])
        s = trocar(s, '###### Art. 3º',
                   f'*(O requerimento previsto neste artigo deve seguir o RAF, instituído pelo art. 1º da [[{autor}#art1]]. '
                   f'Os processos já protocolados com D1 seguem a transição dos arts. 3º e 5º da [[{autor}]].)*\n\n###### Art. 3º')
    textos[alvo] = s
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-014',
               {BASE + a: BASE + r for a, r in (
                   ('52-2004', '192-2007'), ('187-2008', '193-2008'), ('107-1996', '194-1999'))},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
