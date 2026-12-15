"""Revisão reaplicável das portarias IAP do cx-013."""
from cx_003 import bloco, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos, lista
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
174-2013;;
175-2019;;locacao de imovel | irati
176-2005;defeso pesca;piracema | pesca | tamanho minimo de captura
178-2004;conselho-consultivo unidade-conservacao;vila velha | mineropar
178-2010;incendio-florestal queima-ceu-aberto;queima controlada | uso do fogo | estiagem
179-2014;;
18-2003;licenciamento-ambiental reservatorio zoneamento;taquarucu | zoneamento de reservatorio
18-2005;fiscalizacao;carti fios | suspensao de interdicao
18-2009;;ilha do mel | comercio em espaco publico
180-2002;defeso pesca;caranguejo uca | defeso | captura
181-2014;;regional de umuarama | designacao temporaria
182-2008;biodiversidade;parana biodiversidade | compras
182-2015;autorizacao-ambiental;cancelamento de autorizacao
183-2002;pesca;revogacao de portaria
183-2003;reservatorio zoneamento;revogacao de zoneamento | reservatorio
184-2019;autorizacao-florestal supressao-vegetacao;camara tecnica florestal | corte raso | bracatinga
185-2010;cana-de-acucar incendio-florestal queima-ceu-aberto;queima controlada | despalha | uso do fogo
186-2006;pesca;baia de guaratuba | pesca com rede | caceio
"""
EDICOES = {
    '174-2013': ('2013-06-17', 8979, 43),
    '179-2014': ('2014-08-25', 9276, 78),
    '181-2014': ('2014-08-28', 9279, 59),
    '184-2019': ('2019-08-16', 10501, 54),
}
EMENTAS = {
    '174-2013': 'Revoga os efeitos da Portaria IAP nº 162, de 6 de junho de 2013.',
    '175-2019': 'Designa servidor para acompanhar e fiscalizar a locação do imóvel do Escritório Regional do IAP em Irati.',
    '176-2005': 'Fixa o defeso da piracema nas águas de domínio estadual e disciplina exceções e tamanhos mínimos de captura.',
    '179-2014': 'Revoga os efeitos da Portaria IAP nº 154, de 1º de agosto de 2014, em cumprimento a decisão judicial.',
    '18-2003': 'Institui o zoneamento ambiental e define critérios de licenciamento no entorno do reservatório da UHE Taquaruçu.',
    '181-2014': 'Designa chefia temporária do Escritório Regional de Umuarama.',
    '182-2015': 'Cancela autorizações ambientais identificadas por número e protocolo no art. 1º.',
    '186-2006': 'Proíbe a pesca com redes na Baía de Guaratuba e estabelece exceção para a pesca profissional de caceio.',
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
    if chave in ('176-2005', '182-2008', '186-2006'):
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
    if chave == '176-2005':
        i = next(i for i, l in enumerate(linhas) if l.startswith('ANEXO I - TAMANHO'))
        j = linhas.index('Observações:', i)
        registros = []
        for l in linhas[i+2:j]:
            nome, genero, especie, cm = l.rsplit(' ', 3)
            registros.append(f'Nome vulgar: {nome} | Nome científico: {genero} {especie} | Tamanho mínimo: {cm} cm')
        anexos = bloco(1, linhas[i], registros + linhas[j:])
        s = separar_assinatura(s, linhas[i], anexos)
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
        s = nota(s, 'A tabela de 17 registros de tamanho mínimo foi separada da assinatura. Mantida a grafia dos nomes na ficha. A Lei nº 9.059/1995, também citada no art. 5º da Portaria 157/2003, requer conferência.')
    elif chave == '178-2004':
        s = trocar(s, '[[decreto-estadual-4340-2002|', '[[decreto-federal-4340-2002|')
        s = nota(s, 'A alteração insere a MINEROPAR no conselho instituído pela Portaria 41/2004. Compilar a inclusão quando a norma alterada entrar na base.')
    elif chave == '178-2010':
        s = nota(s, 'A Portaria 185/2010 voltou a disciplinar o uso do fogo com exceções e condições para cana-de-açúcar. Conferir o alcance da revogação genérica e se houve atos posteriores.')
    elif chave == '18-2003':
        s = re.sub(r'(?m) (?:\.{3}/)(?=\s|$)', '', s)
        s = acrescentar_anexos(s, ''.join(pendente(n, f'ANEXO {r} — {t}') for n, (r, t) in enumerate((
            ('I', 'Quadro de usos'), ('II', 'Parâmetros de ocupação'), ('III', 'Mapa das zonas')), 1)))
        s = nota(s, 'A ficha termina na lista de usos permissíveis da Zona Urbana do art. 8º e não traz os quadros e o mapa citados no art. 2º. Conferir a integridade da publicação.')
    elif chave == '18-2005':
        s = efeito(s, 'altera', [BASE + '213-2004'])
        s = nota(s, 'O art. 1º suspende a interdição aplicada por meio da Portaria 213/2004.')
    elif chave == '182-2008':
        i = linhas.index('MARILI SILVA DE ARAUJO')
        s = lista(s, 'art1_cpt', linhas[i:i+3])
    elif chave == '183-2003':
        s = trocar(s, 'Revogar as Portarias IAP n° 097/2003, nº 098/2003, nº 099/2003 e nº 100/2003.',
                   'Revogar as Portarias IAP [[portaria-iap-97-2003|n° 097/2003]], [[portaria-iap-98-2003|nº 098/2003]], [[portaria-iap-99-2003|nº 099/2003]] e [[portaria-iap-100-2003|nº 100/2003]].')
    elif chave == '185-2010':
        s = campo(s, 'data_publicacao', '2010-09-09')
        s = nota(s, 'A ficha indica 06/09/2010, mas o link cadastrado mostra o ato no Diário Oficial nº 8300 de 09/09/2010. Conferir eventual primeira publicação ou republicação e os efeitos sobre a Portaria 178/2010.')
    elif chave == '186-2006':
        s = lista(s, 'art1_par2', [l for l in linhas if l.startswith('Ponto ')])
        s = separar_assinatura(s, 'ANEXO I', pendente(1, 'ANEXO I — Mapa da linha delimitadora'))
        s = nota(s, 'A ficha não contém o mapa. Os pontos 1 e 5 têm grafia ou coordenada a conferir no original. As Portarias 110/2007 e 115/2007 voltaram a disciplinar a pesca com redes na baía com outro traçado. Conferir revogação tácita.')
    return s


def main():
    dados = {r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos = {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(chave, s, fila[a], tags)
    alvo = BASE + '100-2003'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    textos[alvo] = s.replace('[[portaria-iap-183-2003#art1]]. A ficha do SIA identifica o revogador.',
                            '[[portaria-iap-183-2003#disposicao1]]. Revogação expressa.')
    alvo = BASE + '224-2015'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    if '[[portaria-iap-184-2019#art8]]' not in s:
        s = revogada(s, BASE + '184-2019', 'art8', 'Revogação expressa.')
    textos[alvo] = s
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-013',
               {BASE + a: BASE + r for a, r in (
                   ('162-2013', '174-2013'), ('154-2014', '179-2014'),
                   ('187-2001', '180-2002'), ('51-2001', '183-2002'),
                   ('97-2003', '183-2003'), ('98-2003', '183-2003'), ('99-2003', '183-2003'))},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
