"""Revisão cx-001. Rodar após reconverter as 15 portarias com sia.py --forcar."""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sia

RAIZ = Path(sia.RAIZ)
CONSULTAS = RAIZ / 'consultas'
LOTE = {int(a.split('-')[2]): a for a in """
portaria-iap-139-2016 portaria-iap-156-2009 portaria-iap-157-1998 portaria-iap-158-2009
portaria-iap-166-2008 portaria-iap-190-2015 portaria-iap-193-2006 portaria-iap-203-2016
portaria-iap-204-2016 portaria-iap-210-2018 portaria-iap-212-2013 portaria-iap-221-2012
portaria-iap-222-2012 portaria-iap-225-2011 portaria-iap-227-2018
""".split()}

TAGS = {
    139: 'autorizacao-florestal especie-ameacada supressao-vegetacao',
    156: 'autorizacao-florestal empreendimento-rodoviario licenciamento-ambiental',
    157: 'anuencia autorizacao-ambiental autorizacao-florestal delegacao-competencia fiscalizacao licenciamento-ambiental',
    158: 'estudo-ambiental impacto-ambiental licenciamento-ambiental',
    166: 'autorizacao-ambiental autorizacao-florestal licenca-previa licenciamento-ambiental taxa-ambiental',
    190: 'licenciamento-ambiental supressao-vegetacao',
    193: 'autorizacao-florestal especie-ameacada supressao-vegetacao vegetacao-nativa',
    203: 'autorizacao-florestal licenciamento-ambiental',
    204: 'anuencia licenciamento-ambiental patrimonio-cultural',
    210: 'autorizacao-florestal compensacao mata-atlantica supressao-vegetacao termo-compromisso',
    212: 'fiscalizacao licenciamento-ambiental',
    221: 'app autorizacao-ambiental especie-exotica restauracao-ecologica',
    222: 'area-urbana autorizacao-florestal supressao-vegetacao',
    225: 'area-urbana autorizacao-florestal supressao-vegetacao',
    227: 'compensacao impacto-ambiental licenciamento-ambiental unidade-conservacao',
}

AMBITOS = {
    139: 'autorizacao florestal | supressao de vegetacao | floresta ombrofila mista | corte de arvore',
    156: 'rodovia | via municipal | malha viaria | obra viaria | faixa de dominio | estrada',
    190: 'licenciamento no litoral | litoral do parana | camara tecnica multidisciplinar | colit',
    193: 'corte isolado | corte raso | vegetacao nativa | material lenhoso | autorizacao florestal',
    203: 'licenciamento no litoral | litoral do parana | camara tecnica multidisciplinar | autorizacao florestal | gerenciamento de residuos solidos | posto de combustivel',
    204: 'bem tombado | bens tombados | tombamento | area tombada | patrimonio cultural',
    210: 'compensacao ambiental | compensacao florestal | mata atlantica | supressao de vegetacao | desmate',
    221: 'substituicao de floresta | especie exotica | floresta homogenea | app | area de preservacao permanente | mata ciliar',
    222: 'autorizacao florestal | corte isolado | corte raso | bracatinga | material lenhoso | substituicao de floresta | supressao de vegetacao',
    225: 'autorizacao florestal | corte de vegetacao | corte raso | corte isolado | supressao de vegetacao | desmate',
    227: 'compensacao ambiental | significativo impacto ambiental | camara de compensacao ambiental',
}
EMENTAS = {
    139: 'Suspende por 60 dias a Portaria IAP nº 108/2014 e a concessão de novas autorizações florestais nas hipóteses previstas nos arts. 2º e 3º.',
    190: 'Designa a Câmara Técnica Multidisciplinar para analisar processos de licenciamento ambiental do litoral do Paraná.',
    204: 'Exige anuência da Secretaria de Estado de Cultura no licenciamento de empreendimentos que afetem bens tombados, em processo de tombamento ou seu entorno.',
    210: 'Estabelece critérios de compensação pela supressão florestal nos termos do art. 17 da Lei da Mata Atlântica.',
    222: 'Complementa a Portaria IAP nº 225/2011 com quadro de exigências de publicação e certidão em áreas urbanas e rurais.',
    227: 'Suspende por seis meses a cobrança de compensação ambiental e cria grupo de trabalho para propor regulamentação estadual.',
}
PUBLICACAO = {
    139: ('2016-07-11', '9737, p. 129'),
    204: ('2016-11-01', '9814, p. 53'),
    212: ('2013-08-06', '9015, pp. 63–65'),
    221: ('2012-11-13', '8838, pp. 37–38'),
    222: ('2012-11-13', '8838, pp. 38–39'),
    225: ('2011-10-13', '8568, p. 67'),
}


def trocar(s, antigo, novo):
    assert s.count(antigo) == 1, antigo
    return s.replace(antigo, novo)


def campo(s, chave, valor):
    s, n = re.subn(rf'^{chave}: .*$', lambda _: f'{chave}: {valor}', s, count=1, flags=re.M)
    assert n == 1, chave
    return s


def ler(s, chave):
    return re.search(rf'^{chave}: (.*)$', s, re.M)[1]


def nota(s, texto):
    return s.rstrip() + '\n- ' + texto + '\n'


def relacao(s, texto):
    return trocar(s, '- Sem observações no cadastro do SIA.', '- ' + texto)


def link(s, texto, alvo):
    return trocar(s, texto, f'[[{alvo}|{texto}]]')


def lista(s, inicio, pai, rotulo, quantidade):
    """Recupera as linhas de uma lista absorvida pelo dispositivo anterior."""
    linha = next(l for l in s.splitlines() if inicio in l and '{#' in l)
    antes, itens = linha.split(inicio, 1)
    partes = re.split(r" - (?!Gabinete\b)", (inicio + itens).removeprefix("- "))
    assert len(partes) == quantidade, partes
    novas = [antes.rstrip()]
    for i, parte in enumerate(partes, 1):
        novas.append(f'- **{rotulo}, marcador {i}** {{#{pai}_mrc{i}}} {parte}')
    return trocar(s, linha, '\n'.join(novas))


def sem_artigos(s):
    inciso = 0

    def dispositivo(m):
        nonlocal inciso
        ordem, t = int(m[1]), m[2]
        if ordem > 68:
            return t
        item = re.match(r'^(\d+(?:\.\d+)?)\. (.*)', t)
        if item:
            ident = item[1].replace('.', '_')
            return f'**Item {item[1]}** {{#ite{ident}}} {item[2]}'
        if ordem == 1:
            return '**Disposição inicial** {#disposicao1} ' + t
        romano = re.match(r'^([IVX]+) - (.*)', t)
        if romano:
            inciso += 1
            assert sia._romano(inciso) == romano[1]
            return f'- **Inciso {romano[1]}** {{#disposicao1_inc{inciso}}} {romano[2]}'
        assert t[1:3] == ') '
        return f'  - **Inciso {sia._romano(inciso)}, alínea "{t[0]}"** {{#disposicao1_inc{inciso}_ali{t[0]}}} {t[3:]}'
    s = re.sub(r'^\*\*Disposição (\d+) .*?\} (.*)$', dispositivo, s, flags=re.M)
    s = re.sub(r'^- O ato não tem artigos: .*$', '- A disposição inicial não tem número. Seguem-se os itens 2 a 24, com subitens 7.1 a 7.3 e 13.1. O item 24 diz “Esta Resolução”.', s, flags=re.M)
    s = s.replace('lei-estadual-10266-1992', 'lei-estadual-10066-1992')
    s = link(s, 'Decreto Estadual nº 884, de julho de 1995', 'decreto-estadual-884-1995')
    s = link(s, 'Resolução nº 31, de 24 de agosto de 1998', 'resolucao-sema-31-1998')
    return nota(s, 'A ementa termina em reticências no SIA. O preâmbulo cita a Lei 10.266, de 07/07/1992. O link aponta para a provável referência, Lei 10.066, de 27/07/1992, que criou o IAP. O Decreto 884 é de 21/06/1995, embora o texto indique julho.')


def quadro(s):
    linha = next(l for l in s.splitlines() if '{#art1_cpt}' in l)
    antes, dados = linha.split(' ATIVIDADE URBANA RURAL Publicação Certidão Publicação Certidão ')
    colunas = ('Urbana, publicação', 'Urbana, certidão', 'Rural, publicação', 'Rural, certidão')
    linhas = [antes]
    while dados:
        m = re.match(r'(.+?) ((?:(?:Sim|Não) ){3}(?:Sim|Não))(?: |$)', dados)
        assert m, dados
        i = len(linhas)
        valores = ' | '.join(f'{c}: {v}' for c, v in zip(colunas, m[2].split()))
        linhas.append(f'- **Art. 1º, quadro, linha {i}** {{#art1_cpt_tab1_lin{i}}} Atividade: {m[1]} | {valores}')
        dados = dados[m.end():]
    assert len(linhas) == 12
    s = trocar(s, linha, '\n'.join(linhas))
    return nota(s, 'Cabeçalhos do quadro repetidos por atividade. Conferência no DIOE, https://dioe.pr.gov.br/portal/edicoes/download/3069/38 e https://dioe.pr.gov.br/portal/edicoes/download/3069/39.')


def termo(s):
    s = trocar(s, ' 5) Projeto Técnico', '\n- **Art. 3º, caput, item 5 (repetido)** {#art3_cpt_ite5_repetido} Projeto Técnico')
    s = s.replace('Art. 3º, caput, alínea', 'Art. 3º, caput, item 5 (repetido), alínea').replace('art3_cpt_ali', 'art3_cpt_ite5_repetido_ali')
    inicio = s.index(' PAULINO HEITOR MEXIA Diretor Presidente')
    fim = s.index('## Relação com outras normas', inicio)
    assert 'TERMO DE COMPROMISSO' in s[inicio:fim]
    s = s[:inicio] + """

---

**Assinaturas** {#assinaturas} PAULINO HEITOR MEXIA – Diretor Presidente do Instituto Ambiental do Paraná

### TERMO DE COMPROMISSO {#anexo1}

Modelo de Termo de Compromisso

---

""" + s[fim:]
    s = re.sub(r'^- Conferência automática do parser: .*\n', '', s, flags=re.M)
    return nota(s, 'O SIA repete o item 5 depois do 6 no art. 3º e passa do art. 9º para o 12. Mantida a numeração. O termo após a assinatura é modelo sem número, identificado como anexo 1 para consulta.')


def revisar(n, s):
    for grafia in ('nº', 'n°'):
        primeira = f'Leis {grafia} 11.352, de 13 de fevereiro de 1996'
        if primeira in s:
            s = link(s, primeira, 'lei-estadual-11352-1996')
            s = link(s, f'{grafia} 13.425, de 07 de janeiro de 2002', 'lei-estadual-13425-2002')
    s = campo(s, 'tags', '[' + ', '.join(sorted(TAGS[n].split())) + ']')
    if n in EMENTAS:
        original = json.loads(ler(s, 'ementa'))
        s = campo(s, 'ementa', sia.yq(EMENTAS[n]))
        s = trocar(s, '**Ementa (cadastro do SIA):** ' + original, '**Ementa (síntese editorial):** ' + EMENTAS[n])
        s = trocar(s, 'sem ementa no texto; ementa do cadastro do SIA', 'sem ementa no texto')
        s = nota(s, f'Ementa redigida a partir dos dispositivos. O cadastro do SIA traz “{original}”.')
    if n in PUBLICACAO:
        data, edicao = PUBLICACAO[n]
        if 'data_publicacao:' not in s:
            s = trocar(s, '\norgao:', f'\ndata_publicacao: {data}\norgao:')
        s = re.sub(r'^- Data de publicação não informada.*\n', '', s, flags=re.M)
        s = nota(s, 'Publicação conferida no DIOE nº ' + edicao + '.')
    if n in (139, 157, 158, 166, 190, 193, 212, 221, 227):
        s = nota(s, 'A cláusula sobre disposições em contrário exige análise de incompatibilidade. Nenhuma revogação tácita foi presumida.')
    if n in (222, 225):
        s = link(s, 'Resolução SEMA/IAP nº 031/1998', 'resolucao-sema-31-1998')
        s = nota(s, 'A referência a “SEMA/IAP nº 031/1998” corresponde à Resolução SEMA 31/1998.')
    if n == 139:
        s = link(s, 'Portaria nº 443 do Ministério do Meio Ambiente (MMA), de 17 de dezembro de 2014', 'portaria-mma-443-2014')
        s = relacao(s, 'O art. 1º suspende temporariamente a Portaria IAP 108/2014. A fila registra prorrogação por 90 dias a partir de 11/01/2017 pela [[portaria-iap-10-2017|Portaria IAP 10/2017]].')
        s = nota(s, 'A suspensão de 60 dias não comprova restrição atual. Conferir a sequência das prorrogações.')
    elif n == 156:
        s = link(s, 'Art. 2º, itens I, II e III', '#art2')
        s = link(s, 'Item III, do Art. 5º', '#art5_cpt_inc3')
    elif n == 157:
        s = sem_artigos(s)
    elif n == 158:
        s = trocar(s, 'conforme ANEXO I,', 'conforme [[#anexo1|ANEXO I]],')
        s = trocar(s, '## Relação com outras normas', '''### ANEXO I {#anexo1}

**Matriz de Impactos Ambientais** #anexo-pendente

O SIA não contém a matriz nem os termos de referência. O [[#art3|art. 3º]] indica como solicitar os anexos em XLS.

## Relação com outras normas''')
        s = nota(s, 'O art. 4º fixa vigência em 01/09/2009, antes da assinatura (10/09) e da publicação (30/09).')
        s = nota(s, 'Art. 1º, § 3º, “c”: o [[resolucao-cema-65-2008#art63|art. 63 da Resolução CEMA 65/2008]] trata da renovação da licença prévia e não contém os incisos I e II citados. No § 2º, repetem-se CONAMA 279/2001 e SEMA 38/2009.')
        s = link(s, 'Resolução Conjunta SEMA / SESA / IAP No. 002/2005', 'resolucao-conjunta-sema-sesa-iap-2-2005')
        s = link(s, 'Resolução Conjunta SEMA/SEAB/IAP No. 001/2007', 'resolucao-conjunta-sema-seab-iap-1-2007')
    elif n == 166:
        s = relacao(s, 'A fila indica alterações pela [[portaria-iap-59-2009|Portaria IAP 59/2009]], ainda pendente de inclusão. Este texto é o original de 2008.')
        s = campo(s, 'alterado_por', sia.fm_list(['portaria-iap-59-2009']))
    elif n == 190:
        s = trocar(s, ' Coordenação: Doraci', '\n- **Art. 1º, coordenação** {#art1_cpt_coordenacao} Coordenação: Doraci')
        s = trocar(s, ' Comissão Técnica: - Alessandra', '\n- **Art. 1º, comissão** {#art1_cpt_comissao} Comissão Técnica: - Alessandra')
        s = lista(s, '- Alessandra', 'art1_cpt_comissao', 'Art. 1º, comissão', 10)
        s = campo(s, 'situacao', 'revogada')
        s = campo(s, 'revogado_por', sia.fm_list([LOTE[203]]))
        rev = 'Revogada pelo [[portaria-iap-203-2016#art8|art. 8º da Portaria IAP 203/2016]].'
        s = trocar(s, '**Preâmbulo**', '> **Situação:** ' + rev + '\n\n**Preâmbulo**')
        s = re.sub(r'^- (?:Sem observações no cadastro|Revogada por).*$', '- ' + rev, s, flags=re.M)
        s = trocar(s, '## Notas de transcrição', '''## Histórico de alterações {#historico-alteracoes}

| Norma | Dispositivo | Efeito |
|---|---|---|
| [[portaria-iap-203-2016#art8]] | Art. 8º | Revogação integral na publicação da portaria revogadora. |

## Notas de transcrição''')
    elif n == 193:
        s = link(s, 'Resolução 031/98 – SEMA/IAP', 'resolucao-sema-31-1998')
        for num in (46, 60, 97):
            s = link(s, f'0{num}/06', f'portaria-iap-{num}-2006')
        s = nota(s, 'O [[resolucao-conjunta-ibama-sema-iap-7-2008#art15|art. 15 da Resolução Conjunta IBAMA/SEMA/IAP 7/2008]] revoga a Portaria 193 de 27/10/2007. Esta é de 27/10/2006. Conferir o ano e a eventual substituição integral da disciplina antes de concluir pela revogação.')
    elif n == 203:
        s = s.replace('[[portaria-iap-224-2015|', '[[portaria-iap-224-2015#art1_par1u|')
        s = link(s, 'Portarias 190/2015', LOTE[190])
        s = trocar(s, ' Comissão Técnica: - Alessandra', '\n- **Art. 1º, comissão** {#art1_cpt_comissao} Comissão Técnica: - Alessandra')
        s = lista(s, '- Alessandra', 'art1_cpt_comissao', 'Art. 1º, comissão', 14)
        s = lista(s, '- Luiz Carlos', 'art2_cpt', 'Art. 2º', 7)
    elif n == 204:
        s = link(s, 'artigo primeiro', '#art1')
        s = s.replace('[[resolucao-cema-65-2008|', '[[resolucao-cema-65-2008#art6|')
    elif n == 210:
        s = termo(s)
        s = s.replace('[[lei-federal-11428-2006|', '[[lei-federal-11428-2006#art17|')
    elif n == 212:
        s = s.replace('Lei Complementar 140/2011', '[[lei-complementar-federal-140-2011|Lei Complementar 140/2011]]')
        s = lista(s, '- indústrias;', 'art3_cpt_inc6', 'Art. 3º, inciso VI', 10)
        s = lista(s, '- empreendimentos imobiliários;', 'art5_cpt_inc11', 'Art. 5º, inciso XI', 7)
        s = nota(s, 'Continuação no DIOE, https://dioe.pr.gov.br/portal/edicoes/download/3828/64 e https://dioe.pr.gov.br/portal/edicoes/download/3828/65.')
    elif n == 221:
        s = link(s, 'Decreto n° 1.502, de 04 de agosto', 'decreto-estadual-1502-1992')
        s = link(s, 'item sete do artigo anterior', '#art4_cpt_ite7')
        s = nota(s, 'O preâmbulo omite o ano do Decreto 1.502 (1992). O art. 8º, § 2º, emprega “SAI” para o sistema referido como SIA no art. 2º. O último considerando começa com “Heterogêneas”, também no DIOE, https://dioe.pr.gov.br/portal/edicoes/download/3069/38.')
    elif n == 222:
        s = quadro(s)
        s = relacao(s, 'O quadro complementa a [[portaria-iap-225-2011|Portaria IAP 225/2011]] sem substituir a redação dos artigos.')
    elif n == 225:
        s = trocar(s, 'COSIDERANDO,', 'CONSIDERANDO,')
        s = nota(s, 'No preâmbulo, “COSIDERANDO” na ficha do SIA foi transcrito como “CONSIDERANDO” conforme o DIOE.')
        s = trocar(s, ' Corte: O termo', '\n- **Art. 1º, corte** {#art1_cpt_mrc1} Corte: O termo')
        s = trocar(s, ' Corte raso: retirada', '\n- **Art. 1º, corte raso** {#art1_cpt_mrc2} Corte raso: retirada')
        s = relacao(s, 'Ver o [[portaria-iap-222-2012#art1|quadro explicativo da Portaria IAP 222/2012]] sobre publicação e certidão.')
        s = nota(s, 'O art. 3º indica o ANEXO 8 da Resolução CEMA 65/2008. Na base, o modelo de certidão do município consta do [[resolucao-cema-65-2008#anexo1|Anexo I]]. Mantida a remissão original.')
    elif n == 227:
        s = s.replace('decreto-estadual-4340-', 'decreto-federal-4340-').replace('decreto-estadual-6848-', 'decreto-federal-6848-')
        s = link(s, 'Lei nº 9.985, de 18 de julho e 2.000', 'lei-federal-9985-2000')
        s = link(s, 'Lei Florestal do Paraná, de nº 11.054, de 11 de janeiro de 1995', 'lei-estadual-11054-1995')
        s = link(s, 'Resolução Conjunta nº 001/2010 – SEMA/IAP', 'resolucao-conjunta-sema-iap-1-2010')
        s = trocar(s, ' Marcos Antonio Pinto - IAP/ERJAC Guilherme', '\n- **Art. 3º, parágrafo único, marcador 1** {#art3_par1u_mrc1} Marcos Antonio Pinto - IAP/ERJAC\n- **Art. 3º, parágrafo único, marcador 2** {#art3_par1u_mrc2} Guilherme')
        for i in range(3, 8):
            s = s.replace(' 01 (um) representante', f'\n- **Art. 3º, parágrafo único, marcador {i}** {{#art3_par1u_mrc{i}}} 01 (um) representante', 1)
        s = nota(s, 'O terceiro considerando traz “18 de julho e 2.000”. A suspensão da cobrança é por seis meses e o prazo do grupo é de 60 dias. Não se presume prorrogação.')
    s = re.sub(r'^- Linha do SIA omitida por ser cabeçalho de página: .*\n', '', s, flags=re.M)
    if n in (158, 193, 210):
        s = nota(s, 'Foram suprimidos os cabeçalhos de continuação de página.')
    s = re.sub(r'^- \d+ parágrafo\(s\) sem marcador .*\n', '', s, flags=re.M)
    corpo = s.split('\n---\n', 1)[1].split('## Relação com outras normas')[0]
    citadas = sorted(set(re.findall(r'\[\[([a-z0-9-]+)[#|\]]', corpo)) - {LOTE[n]})
    return campo(s, 'cita', sia.fm_list(citadas))


def consultas(textos):
    caminho = CONSULTAS / 'ambitos.json'
    original = caminho.read_text(encoding='utf-8')
    existentes = json.loads(original)['ambitos']
    linhas = []
    for n, termos in AMBITOS.items():
        if LOTE[n] not in existentes:
            valores = json.dumps(termos.split(' | '), ensure_ascii=False)
            linhas.append(f'  "{LOTE[n]}": {valores},')
    if linhas:
        chave = ' "ambitos": {\n'
        caminho.write_text(trocar(original, chave, chave + '\n'.join(linhas) + '\n'), encoding='utf-8')

    caminho = CONSULTAS / 'uso-normas.csv'
    with caminho.open(encoding='utf-8-sig', newline='') as f:
        existentes = {r[0] for r in csv.reader(f, delimiter=';') if r}
    with caminho.open('a', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';', lineterminator='\n')
        for n, s in textos.items():
            if LOTE[n] not in existentes:
                w.writerow([LOTE[n], ler(s, 'norma'), 'portaria', 'estadual', ler(s, 'situacao'),
                            json.loads(ler(s, 'ementa')), 'norma', AMBITOS.get(n, ''), 'incluída na conversão', ''])


def fila():
    linhas = sia.ler_fila()
    revogadas = {'portaria-iap-151-2009': 158, **{f'portaria-iap-{i}-2006': 193 for i in (46, 60, 97)}}
    for r in linhas:
        a = r['arquivo']
        if a in revogadas and r['situacao'] == 'pendente' and r['fonte'] == 'sia':
            r.update(situacao='descartada', responsavel='codex', lote='cx-001',
                     obs=(r['obs'] + ' Revogada por ' + LOTE[revogadas[a]]).strip())
    with open(sia.FILA, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=linhas[0], delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(linhas)
    sia.marcar(set(LOTE.values()), 'convertida', 'cx-001', responsavel='codex')


if __name__ == '__main__':
    arquivos = {n: RAIZ / 'normas' / (a + '.md') for n, a in LOTE.items()}
    textos = {n: revisar(n, p.read_text(encoding='utf-8')) for n, p in arquivos.items()}
    for n, s in textos.items():
        arquivos[n].write_text(s, encoding='utf-8')
    consultas(textos)
    fila()
