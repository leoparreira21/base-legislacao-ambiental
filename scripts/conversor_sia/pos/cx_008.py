"""Revisão reaplicável das portarias IAP do cx-008."""
from cx_003 import bloco, pendente
from cx_007 import separar_assinatura
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, item_numerado, nota, re, revogada, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
110-2010;auditoria licenciamento-ambiental renovacao;renovacao automatica | consultor ambiental | biologia
111-2009;estudo-impacto-ambiental;comissao tecnica | uhe maua | uhe telemaco borba | uhe salto grande | uhe baixo iguacu
111-2010;auditoria licenciamento-ambiental renovacao;renovacao automatica | consultor ambiental | quimica
112-2005;aquicultura licenciamento-ambiental reservatorio tanque-rede;cultivo em tanque rede | aquicultura | reservatorio de itaipu
112-2011;anuencia;central geradora hidreletrica | cgh | anuencia previa
113-1996;reposicao-florestal serflor;credito antecipado | proposta tecnica de reflorestamento
114-1996;reposicao-florestal serflor;credito em arvores | projeto tecnico de reflorestamento
114-1998;app autorizacao-florestal licenciamento-ambiental;faixa marginal | curso hidrico | restauracao de app
115-1996;reposicao-florestal serflor;plano de corte | desbaste | corte raso
115-2007;pesca;pesca com rede | baia de guaratuba | tainha
116-1996;arvore-isolada floresta-plantada reposicao-florestal;informacao de corte | declaracao de origem | desbaste
117-2003;licenciamento-ambiental posto-combustivel;camara tecnica | posto de combustivel
117-2010;autorizacao-florestal reposicao-florestal serflor;palmito | corte de palmito | plantio de palmito
118-1996;reposicao-florestal serflor;corte de essencias nativas | formulario f
118-2004;autorizacao-florestal manejo-florestal especie-ameacada;camara tecnica florestal | corte raso | manejo florestal
118-2016;;
119-1996;laudo-tecnico reposicao-florestal serflor vistoria;laudo de vistoria tecnica | formulario h
119-2016;sicar;cancelamento do car | cadastro ambiental rural
"""
FORMULARIOS_AUSENTES = {
    '113-1996': ('B', 'B1'),
    '114-1996': ('C', 'C1'),
    '115-1996': ('E',),
    '116-1996': ('D', 'G'),
    '118-1996': ('F',),
    '119-1996': ('H',),
}


def acrescentar_anexos(s, anexos):
    return trocar(s, '## Relação com outras normas', anexos + '## Relação com outras normas')


def palmito(s, item):
    linhas = sia.campos(sia.baixar(item['link']))['linhas']
    indices = [i for i, l in enumerate(linhas) if l.startswith('FORMULÁRIO “')]
    assert len(indices) == 5, indices
    titulos = ('Vinculação de reflorestamentos', 'Indicação para crédito de árvores',
               'Laudo de vistoria técnica', 'Plano de corte', 'Informação de corte com declaração de origem')
    anexos = ''.join(bloco(n, f'ANEXO {rotulo} — {titulo}', linhas[i:j])
                     for n, (rotulo, titulo, i, j) in enumerate(
                         zip(('I', 'II', 'III', 'IV', 'V'), titulos, indices, indices[1:] + [len(linhas)]), 1))
    s = separar_assinatura(s, 'FORMULÁRIO “C”', anexos)
    s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
    return nota(s, 'Os cinco formulários reproduzidos na ficha foram separados do fecho. A posição de campos e células nos modelos foi linearizada pelo SIA. Conferir com a publicação antes de usar os formulários.')


def lista(s, ancora, partes):
    linha = next(l for l in s.splitlines() if '{#' + ancora + '}' in l)
    inicio = linha.index(partes[0])
    assert linha[inicio:] == ' '.join(partes), ancora
    itens = [f'- **Marcador {i}** {{#{ancora}_mrc{i}}} {p}'
             for i, p in enumerate(partes, 1)]
    return trocar(s, linha, linha[:inicio].rstrip() + '\n' + '\n'.join(itens))


def separar_licencas(s):
    padrao = r' (2\.[123] [–-] LICENÇA[^\n]*)'
    s, total = re.subn(padrao, lambda m: '\n  - **Item 2.' + m[1][2] + '** {#art6_cpt_inc2_ite' + m[1][2] + '} ' + m[1], s)
    assert total == 3
    s = re.sub(r'(?m)^(  - \*\*Art\. 6º, caput, inciso II, alínea "[a-z]"\*\* \{#art6_cpt_inc2_)ali([a-z])-dup([23])\}',
               r'  \1ite\3_ali\2}', s)
    antes, depois = s.split('{#art6_cpt_inc2_ite2}', 1)
    inicio, previa = antes.split('{#art6_cpt_inc2_ite1}', 1)
    s = inicio + '{#art6_cpt_inc2_ite1}' + re.sub(
        r'(?m)^(  - \*\*Art\. 6º, caput, inciso II, alínea "[a-z]"\*\* \{#art6_cpt_inc2_)ali',
        r'  \1ite1_ali', previa) + '{#art6_cpt_inc2_ite2}' + depois
    return nota(s, 'As listas de alíneas de LP, LI e LO foram separadas pelos itens 2.1, 2.2 e 2.3 da fonte. A lista do item 2.1 pula a alínea i. O Anexo II citado é da instrução normativa de 2004, a conferir na fonte própria.')


def revisar(s, chave, item, tags):
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    if re.search(r'disposiç[õo]es (?:anteriores )?em contr[áa]rio|disposiç[õo]es contr[áa]rias', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave in FORMULARIOS_AUSENTES:
        anexos = ''.join(pendente(n, f'Formulário {f}') for n, f in enumerate(FORMULARIOS_AUSENTES[chave], 1))
        s = acrescentar_anexos(s, anexos)
        s = nota(s, 'A ficha do SIA não reproduz os formulários. Conferir na edição original do Diário Oficial.')
    if chave == '111-2009':
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
        s = lista(s, 'art1_cpt', [l for l in linhas if l.startswith('- ')])
    elif chave == '112-2005':
        s = separar_licencas(s)
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
    elif chave == '114-1998':
        s = item_numerado(s)
        s = nota(s, 'O preâmbulo cita “Resolução do CONAMA nº 044/85” e o item 1 cita “Resolução CONAMA nº 004/85”. Conferir qual remissão consta no Diário Oficial. A Lei Federal nº 4.771/1965 foi revogada posteriormente.')
    elif chave == '115-2007':
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
        s = lista(s, 'art1_par1', [l for l in linhas if re.match(r'^[123] 22 J ', l)])
        anexos = pendente(1, 'ANEXO I — Mapa com a linha divisória',
                          'A ficha contém apenas o título: “Mapa contendo a linha divisória. A leste desta a pesca está proibida”.')
        s = separar_assinatura(s, 'ANEXO I', anexos)
        s = nota(s, 'O cabeçalho de continuação da ficha indica Portaria 110/2007 e o fecho registra 03/07/2007. O título indica Portaria 115 de 02/07/2007. As coordenadas do ponto 1 aparecem no art. 1º com “136088” na ficha, ante “7136088” no ato revogado. Conferir o mapa e a publicação.')
    elif chave == '117-2003':
        s = revogada(s, BASE + '124-2004', 'art1', 'Revogação indicada na ficha do SIA.')
        s = s.replace('[[portaria-iap-124-2004#art1]]', '[[portaria-iap-124-2004]]')
    elif chave == '117-2010':
        s = palmito(s, item)
        s = nota(s, 'O link de Diário Oficial na ficha leva a uma edição de julho de 2018. Conferir a publicação de 2010.')
        s = editorial(s, 'Estabelece normas e procedimentos para a proteção, o plantio e o corte de palmito e institui formulários do SERFLOR.')
    elif chave == '118-2004':
        s = re.sub(r'(?m)^(?:data_publicacao|publicacao):.*\n', '', s)
        s = nota(s, 'O cabeçalho indica “D.O.E.PR. Nº 0000 DE 00/05/2004”. A data da ficha coincide com a assinatura e a edição do Diário Oficial requer conferência.')
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
        i = linhas.index('FLORESTAIS:')
        j = next(k for k in range(i, len(linhas)) if linhas[k].startswith('Art. 4'))
        s = lista(s, 'art3_cpt', linhas[i:j])
    elif chave == '118-2016':
        s = editorial(s, 'Torna sem efeito a Portaria IAP nº 111, de 13 de junho de 2016.')
        s = efeito(s, 'revoga', [BASE + '111-2016'])
        s = nota(s, 'A ficha indica equívoco no sistema eletrônico de numeração. Conferir a publicação e a natureza do ato tornado sem efeito.')
    elif chave == '119-2016':
        s = trocar(s, 'data_assinatura: 2016-06-17', 'data_assinatura: 2016-06-17\n'
                   'data_publicacao: 2016-06-20\npublicacao: "Diário Oficial nº 9722, p. 90"')
        s = acrescentar_anexos(s, pendente(1, 'ANEXO — Requerimento de cancelamento do CAR (RC_CAR)'))
        s = nota(s, 'A publicação confirma a data e o dispositivo, mas não traz o formulário na página do ato: https://dioe.pr.gov.br/portal/edicoes/download/6680/90.')
    return s


def main():
    dados = {r[0]: r[1:3] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos = {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(s, chave, fila[a], tags)
    alvo = BASE + '110-2007'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    revogador = BASE + '115-2007'
    if revogador not in s.split('revogado_por: ', 1)[1].splitlines()[0]:
        s = revogada(s, revogador, 'art4', 'Revogação expressa.')
    textos[alvo] = s
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-008',
               {BASE + alvo: BASE + autor for alvo, autor in (
                   ('53-2005', '111-2009'), ('108-1996', '116-1996'),
                   ('111-2016', '118-2016'), ('130-2002', '118-2004'))},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
