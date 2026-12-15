"""Revisão reaplicável das portarias IAP do cx-010."""
from cx_003 import bloco, pendente
from cx_007 import marcadores, separar_assinatura
from cx_008 import acrescentar_anexos
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
133-2009;licenciamento-ambiental reservatorio zoneamento;salto osorio | zoneamento de reservatorio
134-1997;biodiversidade icms-ecologico unidade-conservacao;icms ecologico | coeficiente de conservacao | cadastro estadual de unidades de conservacao
134-2009;licenciamento-ambiental reservatorio zoneamento;salto santiago | zoneamento de reservatorio
135-2003;app reserva-legal;revogacao parcial | sisleg
136-2005;multa divida-ativa;multa ambiental | guia de recolhimento
136-2006;auditoria;auditoria ambiental compulsoria
136-2011;armazenamento-temporario transbordo-residuos;residuo | transbordo | armazenamento temporario
137-2016;apreensao fauna;animal silvestre | guarda provisoria | termo de deposito
139-2004;posto-combustivel;posto de combustivel | reratificacao
140-2006;irrigacao licenciamento-ambiental vistoria;programa de irrigacao noturna | pin
140-2015;;
141-2003;aterro-sanitario residuo-solido-urbano;ponta grossa | aterro sanitario
142-2003;aterro-sanitario residuo-solido-urbano;londrina | aterro sanitario
142-2006;auditoria;auditoria ambiental compulsoria
142-2009;fiscalizacao licenciamento-ambiental;procedimento operacional padrao | pop 017 | pop 018
142-2016;licenciamento-ambiental;monte alegre papeis | cancelamento de portaria
143-2006;irrigacao licenciamento-ambiental vistoria;programa de irrigacao noturna | pin
145-2003;;ilha do mel | suspensao de obras
"""


def anexos_ficha(s, linhas, padrao, titulos, pendente_mapa=False):
    pontos = [i for i, l in enumerate(linhas) if re.fullmatch(padrao, l)]
    assert len(pontos) == len(titulos), pontos
    anexos = []
    for n, (i, j, titulo) in enumerate(zip(pontos, pontos[1:] + [len(linhas)], titulos), 1):
        if n == 1 and pendente_mapa:
            anexos.append(pendente(n, titulo))
        else:
            anexos.append(bloco(n, titulo, linhas[i+1:j]))
    s = separar_assinatura(s, linhas[pontos[0]], ''.join(anexos))
    return re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)


def revisar(chave, s, item, tags):
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    if re.search(r'disposiç[õo]es (?:em|ao) contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave in ('134-1997', '141-2003', '142-2003'):
        s = re.sub(r'(?m)^(?:data_publicacao|publicacao):.*\n', '', s)
        s = nota(s, 'A ficha tem campos zerados no cabeçalho da publicação. Conferir a data e a edição do Diário Oficial.')
    if chave in ('141-2003', '142-2003'):
        s = trocar(s, '[[decreto-estadual-1502-1996|', '[[decreto-estadual-1502-1992|')
        s = nota(s, 'O preâmbulo data o Decreto 1.502 de 13/02/1996. O regulamento do IAP é o Decreto 1.502 de 04/08/1992. A grafia original foi preservada no texto.')
    if chave in ('133-2009', '134-2009', '134-1997', '142-2009'):
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
    if chave in ('133-2009', '134-2009'):
        nomes = ('ANEXO I — Mapa do zoneamento do reservatório e entorno',
                 'ANEXO II — Tabela de usos e condicionantes')
        s = anexos_ficha(s, linhas, r'Anexo (?:I|II) – .*', nomes, pendente_mapa=True)
        s = nota(s, 'O mapa está ausente da ficha. A tabela do Anexo II conserva os blocos e a ordem da ficha, que perdeu a posição das colunas de usos e condicionantes. Conferir o original antes de classificar um uso. O texto também conserva a expressão “projeto de Lei” onde consta na ficha.')
        if chave == '134-2009':
            s = trocar(s, '[[lei-federal-257-2001|', '[[lei-federal-10257-2001|')
            s = nota(s, 'O art. 16 cita “Lei 257/2001” para o Estatuto da Cidade, Lei 10.257/2001. O preâmbulo cita “Decreto 0771” com a data que a portaria paralela de Salto Osório atribui ao Decreto 077. Conferir a numeração na publicação.')
    elif chave == '134-1997':
        nomes = ('ANEXO I — Categorias de manejo',
                 'ANEXO II — Conceitos de cálculo',
                 'ANEXO III — Fatores de conservação básicos e intervalos de escores',
                 'ANEXO IV — Fatores de conservação dos espaços do entorno')
        s = anexos_ficha(s, linhas, r'ANEXO I(?:I|II|V)?', nomes)
        s = nota(s, 'Os quatro anexos foram separados do fecho. As tabelas e fórmulas seguem a extração linearizada do SIA. Conferir células e símbolos com a publicação. No corpo, o art. 15 e letras do inciso II do art. 16 reaparecem na ficha.')
    elif chave == '135-2003':
        s = nota(s, 'O art. 1º revoga apenas o art. 7º da Portaria 207/2002, que continua apta à inclusão na fila. O art. 3º revoga expressamente a Portaria 128/2003. Conferir a sequência dos atos quanto aos efeitos sobre o SISLEG.')
    elif chave in ('136-2006', '142-2006'):
        s = marcadores(s, 'art1_cpt', ' - ', 12)
        s = nota(s, 'A ficha contém texto muito semelhante ao da Portaria IAP ' +
                 ('142/2006.' if chave == '136-2006' else '136/2006.') +
                 ' Conferir a sequência de publicação antes de inferir substituição.')
    elif chave == '137-2016':
        s = trocar(s, 'data_assinatura: 2016-07-01', 'data_assinatura: 2016-07-01\n'
                   'data_publicacao: 2016-07-06\npublicacao: "Diário Oficial nº 9734, p. 100–102"')
        s = acrescentar_anexos(s, pendente(1, 'ANEXO I — Modelo de TDAS') +
                               pendente(2, 'ANEXO II — Modelo de TGAS'))
        s = nota(s, 'Os dois modelos estão ausentes da ficha e não acompanham o texto nas páginas 100 a 102 do DIOE consultadas. O inciso II aparece depois do § 5º no SIA e no Diário Oficial. Os parágrafos sétimo a décimo primeiro foram normalizados sem suprimir texto normativo.')
    elif chave == '139-2004':
        s = efeito(s, 'altera', [BASE + '124-2004'])
        s = re.sub(r'(?m)(\bseguinte redação:) (“Anular .+”)\.?$', r'\1\n\n> \2', s)
        s = nota(s, 'A retificação troca “Revogar” por “Anular” no art. 5º da Portaria IAP 124/2004 e conserva a data de cessação dos efeitos.')
    elif chave in ('140-2006', '143-2006'):
        s = nota(s, 'As duas fichas do Programa de Irrigação Noturna têm a mesma data de assinatura e indicam 17/08/2006 como prazo final. Conferir ambas as publicações e eventual republicação.')
    elif chave == '140-2015':
        s = editorial(s, 'Revoga os efeitos da Portaria IAP nº 118/2015.')
        s = nota(s, 'O art. 1º declara efeitos a partir de 19/06/2015, antes da publicação de 24/07/2015.')
    elif chave == '142-2009':
        s = anexos_ficha(s, linhas, r'PROCEDIMENTO OPERACIONAL PADRÃO No\. 01[78]',
                         ('POP 017 — Fluxos na DIRAM', 'POP 018 — Fluxos nos escritórios regionais'))
        s = nota(s, 'O art. 2º indica efeitos a partir de 01/01/2009. A ficha contém os dois POPs, mas apresenta quadros e fluxos sem o arranjo visual e sem reproduzir todos os elementos referidos pelos POPs.')
    elif chave == '142-2016':
        s = editorial(s, 'Cancela a Portaria IAP nº 17, de 2 de fevereiro de 2015, após a emissão de licença de operação de regularização.')
        s = efeito(s, 'revoga', [BASE + '17-2015'])
    elif chave == '145-2003':
        s = re.sub(r'(?m)^publicacao:.*\n', '', s)
        s = re.sub(r'(?m)^(> \*\*Ementa[^\n]*\n)',
                   r'\1\n> **Situação:** Revogada por [[portaria-iap-48-2004]], segundo a ficha do SIA.\n', s, count=1)
        s = nota(s, 'A suspensão original tinha duração de 180 dias. A ficha indica 10/10/2003 como publicação, com o número da edição zerado.')
    return s


def main():
    dados = {r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos = {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(chave, s, fila[a], tags)
    autor = BASE + '139-2004'
    alvo = BASE + '124-2004'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    s = efeito(s, 'alterado_por', [autor])
    if '{#art5_cpt} Revogar a ' in s:
        s = trocar(s, '{#art5_cpt} Revogar a ', '{#art5_cpt} Anular a ')
        atual = next(l for l in s.splitlines() if '{#art5_cpt}' in l)
        s = trocar(s, atual, atual.removesuffix(' CUMPRA-SE.') +
                   f'\n\n*(Redação dada pelo art. 1º da [[{autor}#art1]].)*\n\nCUMPRA-SE.')
    textos[alvo] = s
    alvo = BASE + '117-2003'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    anterior = 'Revogada por [[portaria-iap-124-2004#art5]],'
    if anterior in s:
        s = trocar(s, anterior,
                   f'Anulada pelo art. 5º da [[portaria-iap-124-2004#art5]], na redação da [[{autor}#art1]],')
    textos[alvo] = s
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-010',
               {BASE + a: BASE + r for a, r in (
                   ('128-2003', '135-2003'), ('118-2015', '140-2015'), ('17-2015', '142-2016'))},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
