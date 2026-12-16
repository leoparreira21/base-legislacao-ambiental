"""Revisão reaplicável das portarias IAP e IAT do cx-025."""
from cx_003 import bloco, modelo, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_021 import linhas_fonte, listas
from cx_025_fauna import FONTE_FAUNA, NOTA_TRANSCRICAO_FAUNA, anexos_fauna
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

DADOS = """
iap-97-2004;autorizacao-florestal;palmeira real | pupunha | informacao de corte
iap-97-2016;pesca;revogacao | pesca profissional | pesca amadora
iap-98-2009;especie-exotica-invasora fauna;porco feral | javali | parque estadual de vila velha
iap-98-2016;reservatorio zoneamento;canoas i | itambaraca | zoneamento de reservatorio
iat-10-2021;outorga recursos-hidricos;rio jesuitas | area critica | outorga
iat-100-2026;processo-administrativo;processo administrativo disciplinar
iat-104-2026;conselho-consultivo unidade-conservacao;parque estadual do monge | conselho consultivo
iat-1056-2026;educacao-ambiental unidade-conservacao;pontos focais | patrimonio natural | educacao ambiental
iat-109-2025;licenciamento-ambiental;ilha do mel | construcao | ampliacao
iat-11-2022;restauracao-ecologica semente viveiro;parana mais verde | viveiro | laboratorio de sementes
iat-112-2025;autorizacao-ambiental licenciamento-ambiental;ilha do mel | construcao | ampliacao
iat-113-2022;protecao-dados;dados pessoais | politica de privacidade
iat-113-2025;processo-administrativo;comissao | verificacao preliminar
iat-114-2025;licenciamento-ambiental;condominio de lotes | ortigueira | grupo de trabalho
iat-117-2021;;revogacao | portaria iap 16 de 2019
iat-117-2024;;realocacao | secretaria do turismo
iat-119-2025;unidade-conservacao;gestao de contratos | unidades de conservacao
iat-12-2024;estudo-ambiental fauna licenciamento-ambiental;estudos de fauna | resgate de fauna | monitoramento de fauna
iat-120-2025;;patrimonio | inservibilidade | bens moveis
iat-127-2022;unidade-conservacao;caminho do itupava | trilha | visitação
"""
EMENTAS = {
    'iap-97-2016': 'Revoga seis portarias do IAP, incluindo normas sobre pesca profissional e amadora.',
    'iap-98-2009': 'Disciplina o controle do porco-feral no Parque Estadual de Vila Velha e no entorno.',
    'iap-98-2016': 'Altera o zoneamento de área do reservatório da UHE Canoas I em Itambaracá.',
    'iat-1056-2026': 'Designa pontos focais dos escritórios regionais para atuação junto à Diretoria do Patrimônio Natural e ao Núcleo de Educação Ambiental.',
    'iat-109-2025': 'Suspende temporariamente o licenciamento ambiental de novas construções e ampliações na Ilha do Mel.',
    'iat-112-2025': 'Suspende temporariamente os processos de licenciamento e de autorização ambiental de novas construções e ampliações na Ilha do Mel.',
    'iat-113-2025': 'Institui comissão de verificação preliminar e fixa prazo para conclusão dos trabalhos.',
    'iat-114-2025': 'Designa grupo de trabalho para analisar condomínio de lotes em Ortigueira.',
    'iat-117-2024': 'Designa servidor do IAT para exercer suas atividades junto à Secretaria do Turismo.',
    'iat-119-2025': 'Designa servidores para gestão e fiscalização de contratos das unidades de conservação.',
    'iat-12-2024': 'Disciplina os estudos de fauna no licenciamento ambiental estadual.',
    'iat-120-2025': 'Designa comissão de declaração de inservibilidade e desnecessidade de bens e disciplina suas atribuições.',
}
PUBLICACOES = {
    'iap-97-2016': ('2016-06-03', '9711', 70),
    'iap-98-2016': ('2016-06-06', '9712', 22),
    'iat-10-2021': ('2021-01-13', '10850', 20),
    'iat-100-2026': ('2026-02-11', '12085', 59),
    'iat-104-2026': ('2026-02-19', '12089', 60),
    'iat-1056-2026': ('2026-11-16', '12270', 46),
    'iat-109-2025': ('2025-03-18', '11865', 38),
    'iat-112-2025': ('2025-03-21', '11868', 49),
    'iat-113-2022': ('2022-04-28', '11164', 174),
    'iat-113-2025': ('2025-03-21', '11868', 49),
    'iat-114-2025': ('2025-03-21', '11868', 50),
    'iat-117-2021': ('2021-04-13', '10913', 212),
    'iat-117-2024': ('2024-04-01', '11629', 42),
    'iat-119-2025': ('2025-03-25', '11870', 19),
    'iat-12-2024': ('2024-01-11', '11576', 20),
    'iat-120-2025': ('2025-03-25', '11870', 20),
    'iat-127-2022': ('2022-05-10', '11172', 97),
}
REVOGADOS_IAP = ('220-2004', '82-2005', '220-2011', '242-2011', '211-2012', '212-2014')
MAPA = 'portaria-iap-170-2006'
ALTERADOR = 'portaria-iap-98-2016'
ITUPAVA = 'https://www.iat.pr.gov.br/sites/agua-terra/files/documento/2022-05/Anexo%201%20-%20portaria%20127_2022.docx'
FOCAIS = 'https://www.iat.pr.gov.br/sites/agua-terra/files/documento/2026-11/Portaria-1056-2026-Anexo-unico.pdf'


def publicacao(s, chave):
    data, edicao, pagina = PUBLICACOES[chave]
    linha = re.search(r'^data_assinatura: .*$', s, re.M)[0]
    s = re.sub(r'^data_publicacao: .*\n', '', s, flags=re.M)
    s = trocar(s, linha, linha + f'\ndata_publicacao: {data}\npublicacao: "Diário Oficial nº {edicao}, p. {pagina}"')
    return re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)


def remover_notas_parser(s, padrao):
    return re.sub(r'^- (?:' + padrao + r').*\n', '', s, flags=re.M)


def anexo_focais():
    titulo = '### ANEXO ÚNICO — Relação de servidores e atribuições por Escritório Regional {#anexo1}'
    linhas = []
    for i, (escritorio, servidor, area) in enumerate((l.split('|') for l in QUADRO_FOCAIS.strip().splitlines()), 1):
        linhas.append(f'- **Anexo Único, Tabela 1, linha {i}** {{#anexo1_tab1_lin{i}}} '
                      f'Escritório Regional: {escritorio} | Servidor designado: {servidor} | Área temática: {area}')
    return titulo + '\n\n' + '\n'.join(linhas) + '\n\n'


def viveiros(s, linhas):
    i, j = linhas.index('ANEXO I'), linhas.index('ANEXO II')
    titulo = '### ANEXO I — Viveiros florestais e laboratórios de sementes {#anexo1}'
    registros = []
    for n, linha in enumerate(linhas[i+3:j-2], 1):
        m = re.fullmatch(r'(.+?) [–-] (ER[A-Z]+) (.+)', linha)
        assert m, linha
        registros.append(f'- **Anexo I, Tabela 1, linha {n}** {{#anexo1_tab1_lin{n}}} '
                         f'Viveiro/Laboratório: {m[1]} | Regional: {m[2]} | Município: {m[3]}')
    a = (titulo + '\n\n' + '\n'.join(registros) + '\n\n' +
         modelo(2, 'ANEXO II', 'minuta do Termo de Apoio') +
         modelo(3, 'ANEXO III', 'plano de trabalho'))
    s = separar_final(s, 25, linhas[i-4:i-2], a)
    s = nota(s, 'Os três anexos estavam unidos ao art. 25 na conversão. O cadastro grafa “Revoigada” ao indicar a Portaria IAT 581/2024.')
    return remover_notas_parser(s, r'O texto cita anexo\(s\)|105 parágrafo|Conferência automática do parser:.*art25')


def revisar(chave, s, item):
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if chave in PUBLICACOES:
        s = publicacao(s, chave)
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave == 'iap-97-2016':
        for a in REVOGADOS_IAP:
            n, ano = a.split('-')
            ref = f'{int(n):03d}/{ano}'
            s = trocar(s, ref, f'[[portaria-iap-{a}|{ref}]]')
    elif chave == 'iap-98-2009':
        linhas = linhas_fonte(item)
        i, j = linhas.index('ANEXO II'), linhas.index('ANEXO III')
        a = (modelo(1, 'ANEXO I', 'solicitação para controle do porco-feral') +
             bloco(2, 'ANEXO II — Protocolo de captura de porcos-ferais', linhas[i+1:j]) +
             modelo(3, 'ANEXO III', 'termo de responsabilidade para o manejo de porco-feral') +
             modelo(4, 'ANEXO IV', 'ficha de controle de abate'))
        s = separar_assinatura(s, 'ANEXO I', a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)')
        s = nota(s, 'A ficha passa de um parágrafo único ao art. 2º. O art. 1º não consta dessa transcrição.')
    elif chave == 'iap-98-2016':
        s = efeito(s, 'altera', [MAPA])
        s = acrescentar_anexos(s, pendente(1, 'Mapa da alteração de zoneamento em Itambaracá'))
        s = nota(s, 'Há dois arts. 2º no Diário Oficial, mantidos com âncoras distintas. O mapa citado não acompanha o texto da ficha.')
    elif chave == 'iat-10-2021':
        s = acrescentar_anexos(s, pendente(1, 'ANEXO ÚNICO — Mapa da área crítica do Rio Jesuítas'))
        s = nota(s, 'O art. 1º fornece a coordenada de referência. O mapa ilustrativo não acompanha a ficha.')
    elif chave == 'iat-100-2026':
        s = re.sub(r'(?m)(^\*\*Art\. 1º, caput\*\*.*?) Servidor CPF nº Dispositivo violado Penalidade Prevista\n- \*\*Art\. 1º, caput, inciso V\*\* \{#art1_cpt_inc5\} B\. (.*)$',
                   r'\1\n\n- **Art. 1º, Tabela 1, linha 1** {#art1_tab1_lin1} Servidor: V.B. | CPF: \2', s)
        s = re.sub(r'(?m)(^.*\{#art1_tab1_lin1\} .*?CPF: \S+) (art\. .*?Código Civil) (.*)$',
                   r'\1 | Dispositivo violado: \2 | Penalidade prevista: \3', s)
        s = remover_notas_parser(s, r'1 parágrafo|Conferência automática do parser: inciso inicial V')
        s = nota(s, 'O quadro de identificação do art. 1º foi separado. A abreviação V.B. não é um inciso.')
    elif chave == 'iat-104-2026':
        s = listas(s, 'art2_cpt', 'Art. 2º, caput', ' - ')
        s = nota(s, 'Conferir a substituição da composição instituída pela Portaria IAP 88/2004. A portaria de 2026 não a cita.')
    elif chave == 'iat-1056-2026':
        linhas = linhas_fonte(item)
        inicio = linhas.index('(assinado eletronicamente)')
        s = separar_final(s, 4, linhas[inicio:inicio+3], anexo_focais())
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|4 parágrafo')
        s = nota(s, 'Foram conferidas 85 linhas no anexo original. A sigla do escritório regional foi repetida nas linhas continuadas e foram retirados cabeçalhos repetidos. Fonte oficial: ' + FOCAIS)
    elif chave == 'iat-109-2025':
        s = nota(s, 'A publicação de 18/03/2025 diverge da data de 16/03/2025 do cadastro. Conferir o efeito posterior da Portaria 112/2025.')
    elif chave == 'iat-11-2022':
        s = viveiros(s, linhas_fonte(item))
    elif chave == 'iat-112-2025':
        s = nota(s, 'Conferir a incidência da revogação tácita da Portaria IAT 109/2025. O objeto da suspensão passa a mencionar também autorização ambiental.')
    elif chave == 'iat-113-2022':
        s = nota(s, 'O art. 2º menciona a Controladoria-Geral do Estado. A epígrafe, o art. 1º e o restante do ato identificam o Instituto Água e Terra.')
    elif chave == 'iat-12-2024':
        linhas = linhas_fonte(item)
        i = linhas.index('Anexos:')
        a, documentos = anexos_fauna(item)
        assert not documentos
        s = separar_final(s, 53, linhas[i-2:i], a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)|3 parágrafo')
        s = nota(s, NOTA_TRANSCRICAO_FAUNA + ' PDF oficial: ' + FONTE_FAUNA)
    elif chave == 'iat-120-2025':
        s = nota(s, 'A edição nº 11870, p. 20, confirma a assinatura de 21/03/2025 e a publicação em 25/03/2025. A ficha indica 25/02/2025 como data de publicação. Fonte: https://dioe.pr.gov.br/portal/edicoes/download/15647/20.')
    elif chave == 'iat-127-2022':
        a = modelo(1, 'ANEXO I', 'termo de conhecimento de risco na visitação do Caminho do Itupava')
        a += 'Fonte oficial: ' + ITUPAVA + '\n\n'
        s = acrescentar_anexos(s, a)
        s = remover_notas_parser(s, r'O texto cita anexo\(s\)')
        s = nota(s, 'O endereço do cadastro leva à página do arquivo. O link do Anexo I aponta diretamente para o documento oficial.')
    return s


def atualizar_canoas(s):
    if ALTERADOR in s:
        return s
    s = efeito(s, 'alterado_por', ['portaria-iap-51-2014', ALTERADOR])
    s = trocar(s, 'texto: compilado (atualizado até portaria-iap-51-2014)', f'texto: compilado (atualizado até {ALTERADOR})')
    carimbo = '*(Substituído pelo art. 1º da [[portaria-iap-51-2014#art1]].)*'
    s = trocar(s, carimbo, carimbo +
               f'\n\n**Alteração do zoneamento** {{#anexo3_lin1}} Área de Itambaracá passa de Zona de Proteção Ambiental a Zona Especial Turística, conforme [[{ALTERADOR}#art1]]. #redacao-alterada')
    linha = '| [[portaria-iap-51-2014#art1]] | Anexo III | Substituição do mapa de zoneamento, pendente de transcrição |'
    return trocar(s, linha, linha + f'\n| [[{ALTERADOR}#art1]] | Anexo III | Alteração da zona em Itambaracá |')


def main():
    dados = {'portaria-' + a: (tags, termos) for a, tags, termos in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    pasta = RAIZ / 'normas'
    def ler(slug):
        return (pasta / (slug + '.md')).read_text(encoding='utf-8')

    textos = {a: revisar(a.removeprefix('portaria-'),
                        campo(ler(a), 'tags', '[' + ', '.join(sorted(tags.split())) + ']'), fila[a])
              for a, (tags, _) in dados.items()}
    textos[MAPA] = atualizar_canoas(ler(MAPA))
    descartes = {}
    for a in REVOGADOS_IAP:
        slug = 'portaria-iap-' + a
        autor = 'portaria-iap-97-2016'
        if (pasta / (slug+'.md')).exists():
            s = ler(slug)
            if f'[[{autor}#art1]]' not in s:
                s = revogada(s, autor, 'art1', 'Revogação expressa.')
            textos[slug] = s
        else:
            descartes[slug] = autor
    descartes.update({
        'portaria-iat-473-2025': 'portaria-iat-1056-2026',
        'portaria-iap-16-2019': 'portaria-iat-117-2021',
        'portaria-iat-22-2020': 'portaria-iat-12-2024',
        'portaria-iat-51-2023': 'portaria-iat-12-2024',
    })
    consolidar(textos, {a: d[1] for a, d in dados.items()}, 'cx-025', descartes, incluidas=set(dados))


QUADRO_FOCAIS = """
ERCIA|THIAGO SILVA SOUZA|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERCIA|JOÃO CÉZAR CARDOSO|Biodiversidade e Fauna
ERCIA|CESAR JUNIOR MAIA|Restauração Ambiental e Viveiros
ERCIA|KAREN RAIANE PICCOLI|Educação Ambiental
ERIVA|GLÁUCIA CRISTINA FELDHAUS|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Biodiversidade e Fauna
ERIVA|OTÁVIO VINÍCIUS CARNIATO MILANESI|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Biodiversidade e Fauna
ERIVA|VANESSA DOS SANTOS MARIN COSTA|Biodiversidade e Fauna; Restauração Ambiental e Viveiros; Educação Ambiental
ERIVA|VALDINEI RODRIGUES DA SILVA|Restauração Ambiental e Viveiros
ERIVA|JONAS MARCELO JASKI|Educação Ambiental
ERCAS|ALINE FERNANDA HEBERLE|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Restauração Ambiental e Viveiros; Educação Ambiental
ERCAS|VINÍCIUS UCZAK GÓES|Biodiversidade e Fauna
ERFOZ|ANDRESSA TRES|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERFOZ|HENRIQUE FERREIRA CHAVES|Biodiversidade e Fauna; Educação Ambiental
ERFOZ|SAMUEL STEIMBACH|Restauração Ambiental e Viveiros; Educação Ambiental
ERLON|PATRICIA MOREIRA MARQUES|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERLON|BARBARA DE PAULA VASCONCELLOS DIAS|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERLON|MATHEUS DE OLIVEIRA PERES|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERLON|AMANDA RETT HOMEN|Biodiversidade e Fauna
ERLON|JUSSIANE BARBOSA CHER|Biodiversidade e Fauna
ERLON|RODRIGO SATORU IMAI|Restauração Ambiental e Viveiros; Educação Ambiental; Unidades de Conservação
ERLON|MARIA CRISTINA DA SILVA|Educação Ambiental
ERBEL|JULIANE NESI|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERBEL|SILVAN MARCHESAN|Biodiversidade e Fauna
ERBEL|HENRIQUE MARCOS NOGUEIRA|Restauração Ambiental e Viveiros
ERBEL|ELISE NOCKO SCHIDLOWSKI|Restauração Ambiental e Viveiros
ERBEL|LEUNIR GOTTERT|Educação Ambiental
ERUVI|PATRICIA NAZARIO|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Biodiversidade e Fauna
ERUVI|FRANCIELEN PAOLA DE SÁ|Restauração Ambiental e Viveiros; Educação Ambiental
ERCBA|MARINA GOMES RAMPIM|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERCBA|LETÍCIA ANDRADE CÂMARA|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERCBA|ADELINA MARIA KUHL|Biodiversidade e Fauna
ERCBA|ÂNGELA EGRECIL ANTUNES PANIZZI|Educação Ambiental
ERCBA|FABIOLA DY FÁTIMA DOS SANTOS|Restauração Ambiental e Viveiros
ERGUA|ALLINE HLATKI|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Biodiversidade e Fauna; Educação Ambiental
ERGUA|JOÃO PEDRO DOS SANTOS DE MELLO|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Biodiversidade e Fauna; Educação Ambiental
ERGUA|CARLOS HULL DE ALMEIDA|Restauração Ambiental e Viveiros
ERMAG|PAULO JOSÉ PARAZZI ANDRADE|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERMAG|TATIANE ALVES|Biodiversidade e Fauna; Restauração Ambiental e Viveiros; Educação Ambiental
ERJAC|ELAINE ROSA DO NASCIMENTO|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Biodiversidade e Fauna; Educação Ambiental
ERJAC|ROBSON BACHA FIGUEIREDO|Restauração Ambiental e Viveiros
ERCOP|BRUNA DE LIMA FÁVARO|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Educação Ambiental
ERCOP|REGINALDO ALVES DA SILVA|Biodiversidade e Fauna; Restauração Ambiental e Viveiros
ERCMO|CARLOS EDUARDO PATTA|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Biodiversidade e Fauna
ERCMO|GABRIEL MORADOR UGARELLI|Restauração Ambiental e Viveiros; Unidades de Conservação
ERCMO|OSCAR DE CARVALHO|Educação Ambiental
ERUMU|JENIFER MARTINS FERREIRA DA SILVA|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERUMU|VILSON SIMPLICIO DOS SANTOS|Biodiversidade e Fauna
ERUMU|DAIANE ALMEIDA GENARI|Biodiversidade e Fauna
ERUMU|CIDNEI APARECIDO DA SILVA|Restauração Ambiental e Viveiros; Educação Ambiental
ERIRA|NATHALY LES CHAPIESKI|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERIRA|MARIANE VIVIURKA FERNANDES|Biodiversidade e Fauna
ERIRA|ISADORA MOTA FERNANDES|Restauração Ambiental e Viveiros; Educação Ambiental
ERIRA|MARCO ANTONIO BENTO|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERPGO|JUAREZ ANTONIO RESSAI BASKOSKI|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERPGO|NATALI CALDERARI|Biodiversidade e Fauna
ERPGO|MANOEL ARCENIO PASSOS|Restauração Ambiental e Viveiros
ERPGO|MATHEUS LOPES DEMITO|Educação Ambiental
ERPVI|JOSÉ NELSON CAMPANHA|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Educação Ambiental
ERPVI|DEIVID LINCOLN RECHE|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Biodiversidade e Fauna; Restauração Ambiental e Viveiros
ERPVI|OLAVO BILAC COSTA|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Biodiversidade e Fauna; Educação Ambiental
ERPVI|GUILHERME FACTORI BIANCHI|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERPVI|MATHEUS SIMÕES MAGALHÃES|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERPVI|CRISTIANE BAZZO MIRANDA|Biodiversidade e Fauna
ERPVI|ANDRÉ FAGGION|Biodiversidade e Fauna
ERPVI|ANTÔNIO CARLOS TERTO|Biodiversidade e Fauna; Restauração Ambiental e Viveiros; Educação Ambiental
ERPVI|NEILA DE FATIMA LUIZÃO|Biodiversidade e Fauna; Educação Ambiental
ERTOL|ELIZANRA FERETI|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERTOL|NORCI NODARI|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERTOL|MARISETE LUIZA COLLE DA SILVA|Biodiversidade e Fauna
ERTOL|KAROLINE BAGGIO|Biodiversidade e Fauna
ERTOL|LUIZ HENRIQUE FIORUCCI|Restauração Ambiental e Viveiros
ERTOL|LORIVO LIMBERGER|Restauração Ambiental e Viveiros
ERTOL|DIRLEI FRAGOSO|Restauração Ambiental e Viveiros; Educação Ambiental
ERTOL|SILVANA ROCHEMBACK|Educação Ambiental
ERTOL|MICHELI ANGÉLICA HORBACH|Educação Ambiental
ERPAB|CRISTINA APARECIDA LORENZON|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Educação Ambiental
ERPAB|ANDRESSA FERNANDA DILL|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Biodiversidade e Fauna; Restauração Ambiental e Viveiros; Educação Ambiental
ERPAB|JULIANA DIAS DE CASTRO|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade; Biodiversidade e Fauna
ERPIT|LUÍS AUGUSTO|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERPIT|MÁRCIA SITKO|Biodiversidade e Fauna; Educação Ambiental
ERPIT|KEOMA FREITAS DE SILVA|Restauração Ambiental e Viveiros
ERLIT|CÉLIA CRISTINA LIMA ROCHA|Áreas Protegidas, Unidades de Conservação e ICMS-Ecológico por Biodiversidade
ERLIT|RAFAEL GALVÃO DA SILVA|Biodiversidade e Fauna
ERLIT|LARISSA MARIANA DE SOUZA SALOMÃO|Restauração Ambiental e Viveiros; Unidades de Conservação
ERLIT|CAMILA MOREIRA BATATINHA DE SOUZA|Educação Ambiental; Unidades de Conservação
"""


if __name__ == '__main__':
    main()
