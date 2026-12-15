"""Revisão reaplicável das portarias IAP do cx-015."""
from cx_003 import bloco, pendente
from cx_007 import marcadores, separar_assinatura
from cx_008 import acrescentar_anexos, lista
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, item_numerado, nota, re, revogada, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
195-2015;;cianorte | designacao temporaria
196-2000;licenciamento-ambiental;comissao | normas de licenciamento
196-2004;;
196-2006;autorizacao-florestal manejo-florestal supressao-vegetacao;camara tecnica florestal | autorizacao florestal
196-2011;semente viveiro;muda florestal | semente florestal | viveiro do iap
197-2004;licenciamento-ambiental reservatorio zoneamento;salto caxias | zoneamento
197-2008;licenciamento-ambiental;serraria movel
198-2007;fiscalizacao;acidente ambiental | coordenadoria estadual
199-2019;licenciamento-ambiental reservatorio;pacuera | parigot de souza | grupo de trabalho
2-2000;autorizacao-florestal;formulario d | informacao de corte | essencia florestal nativa
2-2003;balneabilidade pesca;praia impropria | banho | pesca | litoral
20-2003;plano-manejo unidade-conservacao;parque estadual de campinhos | plano de manejo
20-2009;processo-administrativo;setor de recepcao | escritorio regional
201-2007;defeso pesca;piracema | defeso
203-2006;defeso pesca;piracema | defeso
203-2007;autorizacao-ambiental residuo-solido;tratamento de residuo | destinacao final | autorizacao ambiental
203-2009;fiscalizacao residuo-solido-urbano;monitoramento | tratamento de residuo | destinacao final
206-2016;defeso pesca;piracema | defeso
"""
EMENTAS = {
    '195-2015': 'Designa chefia temporária do Escritório Regional de Cianorte.',
    '198-2007': 'Vincula a Coordenadoria Estadual de Acidentes Ambientais ao Departamento de Fiscalização Ambiental do IAP e determina a atualização de seus procedimentos.',
    '199-2019': 'Institui grupo de trabalho para analisar o plano de conservação e uso do entorno do reservatório da UHE Governador Pedro Viriato Parigot de Souza.',
    '2-2003': 'Proíbe banho e pesca em 19 locais considerados impróprios no Boletim de Balneabilidade nº 005 de 2002/2003.',
    '201-2007': 'Fixa o período de defeso da piracema nas águas de domínio estadual e disciplina a pesca e suas exceções.',
    '203-2006': 'Fixa o defeso da piracema de 1º de novembro de 2006 a 28 de fevereiro de 2007 nos rios de domínio estadual.',
    '203-2009': 'Estabelece procedimentos de monitoramento e fiscalização ambiental do tratamento e da destinação final de resíduos sólidos urbanos.',
    '206-2016': 'Estabelece normas para a pesca durante o defeso da piracema nas águas de domínio estadual.',
}


def listas_pesca(s):
    linhas = s.splitlines()
    for art, pai in ((3, 1), (4, 3)):
        inicio = next(i for i, l in enumerate(linhas) if f'{{#art{art}_cpt_ite{pai}}}' in l)
        fim = next(i for i in range(inicio+1, len(linhas)) if not linhas[i].strip())
        for i in range(inicio+1, fim):
            linhas[i] = re.sub(r'^(\s*)- (\*\*Art\. [34]º, caput), (inciso[^\n]+\{#art[34]_cpt_)inc',
                               rf'\1  - \2, item {pai}, \3ite{pai}_inc', linhas[i])
        if art == 3:
            l = linhas[fim-1]
            if ' 2. ' in l and ' 3. ' in l:
                l, dois = l.split(' 2. ', 1)
                dois, tres = dois.split(' 3. ', 1)
                for prefixo in ('Continuação da Portaria IAP',):
                    tres = tres.split(prefixo, 1)[0].rstrip()
                linhas[fim-1:fim] = [l,
                    f'- **Art. 3º, caput, item 2** {{#art3_cpt_ite2}} {dois}',
                    f'- **Art. 3º, caput, item 3** {{#art3_cpt_ite3}} {tres}']
    return '\n'.join(linhas) + '\n'


def revisar(chave, s, item, tags):
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if re.search(r'disposiç[õo]es em contr[áa]rio|disposiç[õo]es contr[áa]rias', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave in ('196-2000', '196-2004', '197-2004', '2-2000', '2-2003'):
        s = re.sub(r'(?m)^(?:data_publicacao|publicacao):.*\n', '', s)
        s = nota(s, 'O cabeçalho da ficha tem campos zerados para o Diário Oficial. Conferir a publicação.')
    if chave in ('196-2006', '20-2009'):
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
    if chave == '196-2000':
        s = item_numerado(s)
        s = efeito(s, 'altera', [BASE + '132-2000'])
    elif chave == '196-2004':
        s = nota(s, 'A ementa data a Portaria 29/1995 de 13/02 e o dispositivo de 11/08. A epígrafe deste ato indica 27/09/2004 e o fecho 17/09/2004. Conferir a identificação dos dois atos.')
    elif chave == '196-2006':
        i = linhas.index('FLORESTAIS:')
        j = next(j for j, l in enumerate(linhas) if l.startswith('Art. 4º'))
        integrantes = [l for l in linhas[i:j] if not l.startswith(('Continuação', 'Parágrafo'))]
        s = lista(s, 'art3_cpt', integrantes)
    elif chave == '196-2011':
        s = nota(s, 'Os dados da conta de recolhimento foram preservados como constam da ficha histórica. Conferir o procedimento atual antes de aplicar o ato.')
    elif chave == '197-2004':
        s = trocar(s, '[[decreto-lei-federal-9785-1999|', '[[lei-federal-9785-1999|')
        titulos = ('Quadro de usos', 'Parâmetros de ocupação', 'Mapa das zonas')
        s = acrescentar_anexos(s, ''.join(pendente(n, f'ANEXO {r} — {t}') for n, (r, t) in enumerate(
            zip(('I', 'II', 'III'), titulos), 1)))
        s = nota(s, 'A ficha não reproduz os quadros e o mapa. A expressão “Decreto Lei Federal nº 9.785/99” foi vinculada à Lei Federal 9.785/1999. As Portarias 225/2004 e 146/2006 tratam do mesmo reservatório. Conferir revogação tácita e as lacunas de incisos na ficha.')
    elif chave == '197-2008':
        s = re.sub(r'(?m)^(> \*\*Ementa[^\n]*\n)',
                   r'\1\n> **Situação:** Revogada por [[portaria-iat-699-2024]], segundo a ficha do SIA.\n', s, count=1)
    elif chave == '199-2019':
        for art in (1, 2):
            l = next(l for l in s.splitlines() if f'{{#art{art}_cpt}}' in l)
            s = marcadores(s, f'art{art}_cpt', ' • ', l.count(' • '))
    elif chave == '2-2000':
        s = nota(s, 'A ficha informa retificação pela Portaria IAP 176/2000. Conferir o texto retificado quando o ato for incluído.')
    elif chave == '2-2003':
        s = nota(s, 'O art. 3º limitou a vigência a 14/03/2003. A data de 20/02/2003 atribuída ao boletim na ementa cadastral é posterior à assinatura e requer conferência.')
    elif chave == '20-2003':
        s = acrescentar_anexos(s, pendente(1, 'Plano de manejo do Parque Estadual de Campinhos'))
        s = nota(s, 'O plano instituído pelo art. 1º não foi reproduzido na ficha.')
    elif chave == '20-2009':
        i = linhas.index('ANEXO I')
        s = separar_assinatura(s, linhas[i], bloco(1, 'ANEXO I — Servidores dos escritórios regionais', linhas[i+1:]))
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
        s = nota(s, 'O item 12 da relação contém somente a sigla ERPGO na ficha. O art. 3º tem o ordinal colado à primeira palavra.')
    elif chave == '201-2007':
        s = nota(s, 'A ficha do ato de 01/11/2007 informa período de 01/11/2006 a 28/02/2007, também mencionado na Portaria 203/2006. Conferir as datas na publicação.')
    elif chave == '203-2007':
        l = next(l for l in s.splitlines() if '{#art1_cpt}' in l)
        s = marcadores(s, 'art1_cpt', ' · ', l.count(' · '))
    elif chave == '203-2009':
        s = nota(s, 'A ficha junta “IAP” ao ano da Portaria 119/2004. A remissão foi conferida pelo artigo revogatório.')
    elif chave == '206-2016':
        s = trocar(s, 'data_assinatura: 2016-10-31', 'data_assinatura: 2016-10-31\n'
                   'data_publicacao: 2016-11-01\npublicacao: "Diário Oficial nº 9814, p. 52"')
        s = listas_pesca(s)
    return s


def main():
    dados = {r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos = {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(chave, s, fila[a], tags)
    alvo = BASE + '194-2006'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    autor = BASE + '196-2006'
    if f'[[{autor}#art13]]' not in s:
        s = revogada(s, autor, 'art13', 'Revogação expressa.')
    textos[alvo] = s
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-015',
               {BASE + a: BASE + r for a, r in (
                   ('97-2006', '196-2006'), ('91-2003', '198-2007'),
                   ('7-1998', '203-2007'), ('119-2004', '203-2009'))},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
