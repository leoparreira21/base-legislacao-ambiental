"""Revisão reaplicável das portarias IAP do cx-016."""
from cx_003 import bloco, modelo, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
207-2002;app reserva-legal;sisleg | agrupamento de municipios | reserva legal
207-2008;licenciamento-ambiental;empreendimento estrategico | encaminhamento de processo
207-2009;aterro-sanitario residuo-solido-urbano;ponta grossa | destinacao de residuos
208-2009;defeso pesca;piracema | defeso
208-2019;;
21-2012;agrotoxico armazenamento-temporario licenciamento-ambiental;bhc | agrotoxico proibido | armazenamento temporario
21-2014;licenciamento-ambiental;litoral | escritorio regional
210-2008;fiscalizacao multa processo-administrativo;infracao ambiental | processo sancionador
211-2005;apa plano-manejo;escarpa devoniana | plano de manejo
211-2008;conversao-multa multa;conversao de multa ambiental | termo de compromisso
211-2009;aterro-sanitario residuo-solido-urbano;maringa | destinacao de residuos
211-2012;pesca;bacia do parana | paranapanema | iguacu
212-2002;;ilha do mel | material de construcao
212-2004;divida-ativa;inscricao de credito | comissao de controle de legalidade
212-2014;pesca;rio ivai | pesca amadora | pesca profissional
215-2011;reservatorio zoneamento;capivari | mapa de zonas
216-2005;auditoria;auditoria ambiental compulsoria | industria sucroalcooleira | sialpar
217-2002;plano-manejo unidade-conservacao;guartela | lauraceas | cerrado | monge | rio guarani
217-2012;licenca-previa licenciamento-ambiental;pequena central hidreletrica | pch
218-2004;defeso pesca;piracema | defeso
"""
EDICOES = {
    '208-2019': ('2019-09-10', 10518, 84),
    '21-2014': ('2014-01-31', 9137, 45),
    '212-2014': ('2014-09-30', 9301, 85),
    '217-2012': ('2012-11-05', 8832, 101),
}
EMENTAS = {
    '208-2009': 'Fixa o defeso da piracema de 1º de novembro de 2009 a 28 de fevereiro de 2010 na rede hidrográfica de domínio estadual.',
    '21-2014': 'Submete à deliberação da Presidência do IAP o licenciamento ambiental na área do litoral delimitada pelo decreto citado.',
    '211-2009': 'Autoriza excepcionalmente a destinação final de resíduos sólidos urbanos gerados no Município de Maringá, sob as condições que estabelece.',
    '217-2002': 'Institui planos de manejo de unidades de conservação estaduais, entre elas os parques do Guartelá, das Lauráceas, do Cerrado, do Monge e do Rio Guarani.',
    '217-2012': 'Disciplina a protocolização e a análise de solicitações de licença prévia para pequenas centrais hidrelétricas.',
}


def anexos(s, linhas, rotulos, titulos):
    pontos = [next(i for i, l in enumerate(linhas) if l.startswith(r)) for r in rotulos]
    resultado = ''.join(bloco(n, t, linhas[i+1:j]) for n, (t, i, j) in enumerate(
        zip(titulos, pontos, pontos[1:] + [len(linhas)]), 1))
    return separar_assinatura(s, linhas[pontos[0]], resultado)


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
    if chave in ('207-2002', '212-2002', '212-2004', '217-2002', '218-2004'):
        s = re.sub(r'(?m)^(?:data_publicacao|publicacao):.*\n', '', s)
        s = nota(s, 'O dia e o número da edição do Diário Oficial estão zerados na ficha. Conferir a publicação.')
    if chave in ('207-2002', '21-2012', '210-2008', '211-2008'):
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
    if chave in ('211-2012', '212-2014'):
        for numero in ('5583-2005', '6514-2008'):
            s = trocar(s, f'[[decreto-estadual-{numero}|', f'[[decreto-federal-{numero}|')
    if chave == '207-2002':
        i = linhas.index('ANEXO IV')
        a = ''.join(modelo(n, f'ANEXO {"I" * n}', t) for n, t in enumerate(
            ('Formulário SISLEG I', 'Formulário SISLEG II', 'Cadastro de Usuário Ambiental'), 1))
        a += bloco(4, 'ANEXO IV — Agrupamento de municípios', linhas[i+1:])
        s = separar_assinatura(s, 'ANEXO I', a)
        s = trocar(s, '###### Art. 7º {#art7}',
                   '###### Art. 7º {#art7}\n\n*(Revogado pelo art. 1º da [[portaria-iap-135-2003#art1]].)*')
        s = re.sub(r'(?m)^(> \*\*Ementa[^\n]*\n)',
                   r'\1\n> **Situação:** A ficha do SIA atribui a revogação integral à [[portaria-iap-128-2003]]. A [[portaria-iap-135-2003]] revogou a 128/2003 e revogou expressamente o art. 7º deste ato.\n',
                   s, count=1)
        s = nota(s, 'O Decreto Estadual 3.320/2004 também é referido na ficha como revogador e contém cláusula genérica. Conferir a sequência e o alcance da repristinação antes de concluir sobre vigência. Os Anexos I a III aparecem só como títulos. O Anexo IV está linearizado na ficha.')
    elif chave == '207-2008':
        s = nota(s, 'O dispositivo final revoga a Portaria 52/2004, que também consta no campo de revogação da Portaria 192/2007. Conferir a sequência das publicações.')
    elif chave in ('207-2009', '211-2009'):
        s = re.sub(r'(?m)^- (\*\*Art\. 1º, caput), alínea ("[a-k]"\*\* \{#art1_cpt_)', r'  - \1, item 3, alínea \2ite3_', s)
        s = nota(s, 'O art. 4º fixa validade de 12 meses, prorrogável em caso de persistência da emergência.')
        if chave == '211-2009':
            s = nota(s, 'A ficha cita Ponta Grossa na ementa. O art. 1º e a página 53 do DIOE consultada confirmam Maringá como município abrangido.')
    elif chave == '21-2012':
        s = anexos(s, linhas, ('ANEXO I',), ('ANEXO I — Locais de armazenamento temporário',))
        s = nota(s, 'A revogação dada no art. 4º se limita ao armazenamento temporário dos produtos tratados no ato. A ficha linearizou as colunas com municípios, locais e endereços no Anexo I.')
    elif chave == '210-2008':
        s = anexos(s, linhas, ('ANEXO I - ', 'ANEXO I-A', 'ANEXO II'),
                   ('ANEXO I — Relatório de apuração', 'ANEXO I-A — Modelo complementar',
                    'ANEXO II — Notificação de sanção'))
        s = nota(s, 'Os três modelos foram separados da assinatura. A ficha não preserva o arranjo das caixas e campos dos formulários.')
    elif chave == '211-2005':
        s = acrescentar_anexos(s, pendente(1, 'Plano de manejo da APA da Escarpa Devoniana'))
        s = nota(s, 'A ficha reproduz o ato de aprovação, sem o plano. O art. 1º da [[portaria-iap-165-2011#art1]] modificou as regras do plano para organismos geneticamente modificados.')
    elif chave == '211-2008':
        s = anexos(s, linhas, ('ANEXO I', 'ANEXO II', 'ANEXO III', 'ANEXO IV'),
                   ('ANEXO I — Modelos de termos de compromisso', 'ANEXO II — Projetos de recuperação e recomposição',
                    'ANEXO III — Relatório de acompanhamento', 'ANEXO IV — Parâmetros para redução da multa'))
        s = nota(s, 'Os quatro anexos foram separados da assinatura. Conferir a posição das células e o preenchimento dos modelos com a publicação. O art. 33 indica efeitos a partir de 01/01/2009.')
    elif chave == '211-2012':
        link = 'https://www.iat.pr.gov.br/sites/agua-terra/arquivos_restritos/files/documento/2023-07/ANEXO_PORTARIA_211_2012.pdf'
        s = acrescentar_anexos(s, pendente(1, 'Anexos sobre pesca', link))
        s = re.sub(r'(?m)^(> \*\*Ementa[^\n]*\n)',
                   r'\1\n> **Situação:** Revogada por [[portaria-iap-97-2016]], conforme a ficha do SIA.\n', s, count=1)
        s = nota(s, 'O endereço dos anexos informado pelo SIA retornou 404. A publicação e o arquivo do IAT requerem conferência.')
    elif chave == '215-2011':
        s = efeito(s, 'altera', [BASE + '5-2002'])
        s = acrescentar_anexos(s, pendente(3, 'ANEXO III — Mapa das zonas da Represa do Capivari'))
        s = nota(s, 'O SIA e a página 17 do DIOE não reproduzem o mapa mencionado no art. 1º. Conferir a publicação antes de compilar a substituição do Anexo III da Portaria 5/2002.')
    elif chave == '216-2005':
        s = efeito(s, 'altera', [BASE + '100-2005'])
        s = nota(s, 'Os prazos de auditoria e entrega de relatórios foram prorrogados até 20/02/2006 exclusivamente para as empresas e empreendimentos do grupo indicado no art. 1º.')
    elif chave == '217-2002':
        s = acrescentar_anexos(s, pendente(1, 'Planos de manejo das unidades relacionadas no art. 1º'))
        s = nota(s, 'A ficha não reproduz os planos. O preâmbulo cita a Lei 6.174 com ano de 1975, a conferir na publicação.')
    elif chave == '218-2004':
        s = trocar(s, '[[decreto-lei-federal-11352-1996|', '[[lei-estadual-11352-1996|')
        s = nota(s, 'A ficha informa reratificação pela Portaria IAP 223/2004. Faltou o art. 8º na sequência transcrita pelo SIA. Conferir o texto compilado quando o ato retificador for incluído.')
        s = nota(s, 'A menção a “Decreto Lei nº 11.352, de 13 de fevereiro de 1996” foi ligada à Lei Estadual nº 11.352/1996, preservando a grafia do original.')
    if chave in ('21-2012', '210-2008', '211-2008'):
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
    return s


def compilar(textos):
    for chave, autor, artigo, comentario in (
        ('136-2011', '21-2012', 1, 'O art. 4º da norma posterior revogou a suspensão exclusivamente quanto ao armazenamento temporário de BHC e de outros agrotóxicos proibidos por lei, nos termos ali definidos.'),
        ('100-2005', '216-2005', 2, 'Os prazos de realização e entrega dos relatórios das auditorias foram prorrogados até 20/02/2006, exclusivamente para as empresas e os empreendimentos indicados no art. 1º da norma posterior.'),
    ):
        alvo = BASE + chave
        s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
        origem = BASE + autor
        if f'[[{origem}]]' not in s:
            s = efeito(s, 'alterado_por', [origem])
            titulo = f'###### Art. {artigo + 1}º'
            s = trocar(s, titulo, f'*({comentario} [[{origem}]].)*\n\n' + titulo)
        textos[alvo] = s
    alvo = BASE + '100-1999'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    if f'[[{BASE}207-2002#art19]]' not in s:
        s = revogada(s, BASE + '207-2002', 'art19', 'Revogação expressa histórica.')
    textos[alvo] = s


def main():
    dados = {r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos = {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(chave, s, fila[a], tags)
    compilar(textos)
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-016',
               {BASE + a: BASE + r for a, r in (
                   ('111-1999', '207-2002'), ('209-1999', '207-2002'), ('52-2004', '207-2008'),
                   ('11-2016', '208-2019'), ('57-2004', '212-2004'), ('125-2012', '217-2012'))},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
