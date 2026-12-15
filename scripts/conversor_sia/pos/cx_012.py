"""Revisão reaplicável das portarias IAP do cx-012."""
from cx_003 import bloco, pendente
from cx_007 import marcadores, separar_assinatura
from cx_008 import acrescentar_anexos, lista
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
157-2005;especie-exotica reserva-legal;arvore exotica | reserva legal
160-2008;cana-de-acucar;despalha | cana de acucar | queima controlada
160-2018;unidade-conservacao;vila velha | caminhada noturna | ingresso
163-2005;autorizacao-florestal vegetacao-nativa;estagio sucessional inicial | autorizacao florestal
163-2008;processo-administrativo;tramite processual | solicitacao de informacao
165-2011;apa plano-manejo ogm;escarpa devoniana | organismo geneticamente modificado
165-2015;licenciamento-ambiental habitacao;las | fundo de arrendamento residencial | far
167-2012;licenciamento-ambiental residuo-solido-urbano;triagem de residuos | barracao de triagem
168-2005;;
169-2004;pesca;restricao de uso da agua | pesca
169-2005;;
17-2007;pesquisa-cientifica unidade-conservacao;autorizacao de pesquisa | unidade de conservacao
17-2009;fauna;ilha do mel | animal domestico | cadastro
170-2006;licenciamento-ambiental reservatorio zoneamento;canoas i | canoas ii | zoneamento
171-2005;pesca;rio pai joao | restricao de uso da agua
171-2016;;estrutura do iap | sigla
171-2019;;
172-2015;conselho-consultivo unidade-conservacao;mata dos godoy | conselho consultivo
"""
EDICOES = {
    '160-2018': ('2018-07-12', 10229, 113),
    '167-2012': ('2012-08-16', 8778, 48),
    '171-2016': ('2016-09-02', 9776, 119),
    '171-2019': ('2019-07-31', 10489, 103),
}
EMENTAS = {
    '165-2015': 'Estabelece critérios para o licenciamento ambiental simplificado de empreendimentos habitacionais de interesse social.',
    '168-2005': 'Torna sem efeito a Portaria IAP nº 161, de 21 de outubro de 2005.',
    '169-2004': 'Proíbe pesca, coleta, práticas desportivas e outros usos da água nos trechos de rios que especifica.',
    '169-2005': 'Torna sem efeito a Portaria IAP nº 162, de 21 de outubro de 2005.',
    '171-2005': 'Proíbe por tempo indeterminado a pesca, a coleta e outros usos da água em trecho do rio Pai João.',
    '171-2016': 'Define as siglas das unidades da estrutura organizacional básica do IAP.',
}


def separar_final(s, artigo, assinatura, anexos):
    inicio, corpo = s.split('{#art' + str(artigo) + '_cpt}', 1)
    texto, _ = corpo.split(' ' + assinatura[0], 1)
    depois = '## Relação com outras normas' + corpo.split('## Relação com outras normas', 1)[1]
    return (inicio + '{#art' + str(artigo) + '_cpt}' + texto +
            '\n\n---\n\n**Assinaturas** {#assinaturas} ' + ' – '.join(assinatura) +
            '\n\n---\n\n' + anexos + depois)


def triagem(s, linhas):
    i = next(i for i, l in enumerate(linhas) if l.startswith('REQUERIMENTO DE LICENCIAMENTO AMBIENTALDOCUMENTO'))
    j = next(i for i, l in enumerate(linhas) if l.startswith('CADASTRO PARA BARRACÕES'))
    inicios = [i, j] + [n for n, l in enumerate(linhas) if re.fullmatch(r'ANEXO [3-7]', l)]
    titulos = ('Requerimento de licenciamento', 'Cadastro de empreendimento', 'Certidão de uso do solo',
               'Questionário do barracão de triagem', 'Quadro de quantidades e destinos',
               'Modelo de súmula para publicação', 'Diretrizes para plano de gerenciamento de resíduos sólidos')
    assert len(inicios) == len(titulos)
    anexos = ''.join(bloco(n, f'ANEXO {n} — {titulo}', linhas[a:b])
                     for n, (titulo, a, b) in enumerate(
                         zip(titulos, inicios, inicios[1:] + [len(linhas)]), 1))
    s = separar_final(s, 16, linhas[i-2:i], anexos)
    return nota(s, 'O art. 16 terminava com a assinatura e os sete anexos embutidos na extração. Os formulários foram separados. O art. 4º inclui 2000 m² em duas classes, conforme a ficha. Conferir o limite na publicação.')


def revisar(chave, s, item, tags):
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
    if chave in ('160-2008', '167-2012', '17-2007', '170-2006', '171-2016'):
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
    if chave == '160-2008':
        i = linhas.index('ANEXO I - FRENTE')
        s = separar_assinatura(s, linhas[i], bloco(1, 'ANEXO I — Comunicação prévia de despalha', linhas[i:]))
        s = nota(s, 'A frente e o verso constam da ficha com os campos linearizados. Conferir as posições no formulário original.')
    elif chave == '160-2018':
        s = lista(s, 'art1_par1', ['Componente Caminhada Noturna', 'Brasileiros: inteira R$ 25,00 meia R$ 12,50'])
    elif chave == '163-2005':
        s = marcadores(s, 'art1_cpt', ' · ', 6)
        s = nota(s, 'O art. 1º dá 21 dias ao grupo de trabalho para propor ajustes aos critérios da Portaria IAP 191/2004.')
    elif chave == '165-2011':
        s = efeito(s, 'altera', [BASE + '211-2005'])
        s = trocar(s, '[[decreto-estadual-4340-2002|', '[[decreto-federal-4340-2002|')
        s = nota(s, 'O art. 1º altera as regras de uso de OGMs do Plano de Manejo aprovado pela Portaria IAP 211/2005. Compilar a alteração quando o plano for incluído.')
    elif chave == '165-2015':
        s = trocar(s, 'Cartório de Regis tro de Imóveis', 'Cartório de Registro de Imóveis')
        s = nota(s, 'A ficha quebra a palavra “Registro” em duas linhas no art. 3º, item 3. A palavra foi recomposta.')
    elif chave == '167-2012':
        s = triagem(s, linhas)
    elif chave in ('168-2005', '169-2005'):
        alvo = '161-2005' if chave == '168-2005' else '162-2005'
        s = efeito(s, 'revoga', [BASE + alvo])
    elif chave == '169-2004':
        s = re.sub(r'(?m)^(> \*\*Ementa[^\n]*\n)',
                   r'\1\n> **Situação:** Revogada por [[portaria-iap-202-2004]], conforme a ficha do SIA.\n',
                   s, count=1)
    elif chave == '17-2007':
        i = linhas.index('ANEXO I')
        s = separar_assinatura(s, linhas[i], bloco(1, 'ANEXO I — Formulário de pesquisa e termo de compromisso', linhas[i+1:]))
        s = lista(s, 'art4_par1u', [l for l in linhas if re.match(r'^v (?:quantidade|duração)\b', l)])
    elif chave == '17-2009':
        s = nota(s, 'A ficha tem dois artigos numerados como art. 3º. Foi mantida a numeração da fonte.')
    elif chave == '170-2006':
        i, j, k = [n for n, l in enumerate(linhas) if re.match(r'^ANEXO (?:I|II|III) [–-]', l)]
        anexos = (bloco(1, linhas[i], linhas[i+1:j]) + bloco(2, linhas[j], linhas[j+1:k]) +
                  pendente(3, linhas[k]))
        s = separar_assinatura(s, linhas[i], anexos)
        s = nota(s, 'A tabela do Anexo I anuncia Z1 a Z5 e a ficha só extrai quatro valores por uso. A posição das células ausentes não é recuperável pela ficha. A legenda usa PS e a tabela PP. O Anexo II tem trechos truncados. O mapa do Anexo III está ausente.')
    elif chave == '171-2016':
        i = next(i for i, l in enumerate(linhas) if l.startswith('Anexo único da Portaria'))
        anexos = bloco(1, 'ANEXO ÚNICO — Siglas das unidades do IAP', linhas[i:])
        s = separar_final(s, 3, linhas[i-2:i], anexos)
        s = nota(s, 'O título do anexo na ficha conserva o número de modelo “XXX”.')
    if chave in ('160-2008', '167-2012', '17-2007', '170-2006', '171-2016'):
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
    return s


def main():
    dados = {r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos = {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(chave, s, fila[a], tags)
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-012',
               {BASE + a: BASE + r for a, r in (
                   ('298-2013', '165-2015'), ('161-2005', '168-2005'),
                   ('162-2005', '169-2005'), ('306-2018', '171-2019'))})


if __name__ == '__main__':
    main()
