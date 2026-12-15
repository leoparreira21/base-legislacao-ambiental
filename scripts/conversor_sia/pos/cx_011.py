"""Revisão reaplicável das portarias IAP do cx-011."""
from cx_003 import bloco, pendente
from cx_007 import marcadores, separar_assinatura
from cx_008 import acrescentar_anexos, lista
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
145-2005;auditoria;auditoria ambiental compulsoria | cadastro de auditor
145-2015;dispensa-licenciamento;cancelamento de dispensa
146-2003;fiscalizacao;manual de fiscalizacao ambiental
146-2006;licenciamento-ambiental reservatorio zoneamento;salto caxias | zoneamento de reservatorio
146-2011;licenca-operacao;spielmann e spielmann | suspensao de licenca
147-2005;;coordenacao | escritorio regional
148-2014;fauna taxa-ambiental;sispass | passeriforme | criador amador
148-2016;;viagem a servico | prestacao de contas
149-2008;avaliacao-ambiental-estrategica licenciamento-ambiental;pequena central hidreletrica | pch | autoproducao
151-2007;plano-manejo unidade-conservacao;pinhao | refugio de vida silvestre
152-2002;balneabilidade;reservatorio de alagados | banho | pesca
152-2007;plano-manejo unidade-conservacao;reserva biologica de sao camilo | plano de manejo
152-2016;licenciamento-ambiental;licenciamento municipal | competencia municipal
153-2007;plano-manejo unidade-conservacao;area de relevante interesse ecologico | cabeca do cachorro | plano de manejo
154-2003;condominio licenciamento-ambiental parcelamento-solo reservatorio;condominio | loteamento | entorno de reservatorio
154-2007;plano-manejo unidade-conservacao;rio dos touros | estacao ecologica
156-2006;unidade-conservacao zona-amortecimento;parque estadual sao camilo | zona de amortecimento
157-2003;pesca defeso;piracema | defeso
"""
PLANOS = {'151-2007', '152-2007', '153-2007', '154-2007'}


def tabelas_caxias(s, linhas):
    i = next(i for i, l in enumerate(linhas) if l.startswith('ANEXO I – ZONAS'))
    j = next(j for j, l in enumerate(linhas) if l.startswith('Anexo II – USO'))
    k = linhas.index('LEGENDA', j)
    primeira = []
    for l in linhas[i+2:j]:
        nome, sigla, perimetro, proporcao = l.rsplit(' ', 3)
        primeira.append(f'Zona: {nome} | Sigla: {sigla} | Perímetro (km): {perimetro} | Percentual: {proporcao}')
    segunda = []
    for l in linhas[j+2:k]:
        uso, resto = l.split(' ', 1)
        valores = re.findall(r'PE \([^)]*\)|Com L\.A\. doIBAMA|PM1?|PE|PR', resto)
        assert len(valores) == 8 and ' '.join(valores) == resto, l
        segunda.append('Uso: ' + uso + ''.join(f' | Z{n}: {v}' for n, v in enumerate(valores, 1)))
    anexos = bloco(1, linhas[i], primeira) + bloco(2, linhas[j], segunda + linhas[k:])
    s = separar_assinatura(s, linhas[i], anexos)
    return re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)


def revisar(chave, s, item, tags):
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    if chave in ('146-2003', '152-2002', '154-2003', '157-2003'):
        s = re.sub(r'(?m)^(?:data_publicacao|publicacao):.*\n', '', s)
        s = nota(s, 'A ficha traz número e dia zerados no cabeçalho de publicação. Conferir a data e a edição do Diário Oficial.')
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave in PLANOS:
        s = trocar(s, '[[decreto-estadual-4340-2002|', '[[decreto-federal-4340-2002|')
        s = marcadores(s, 'art4_cpt', ' · ', 6)
        s = acrescentar_anexos(s, pendente(1, 'Plano de manejo aprovado'))
        s = nota(s, 'O plano aprovado no art. 1º integra o ato, segundo o art. 3º. A ficha não reproduz o plano.')
    if chave == '145-2005':
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
        especialidades = [l for l in linhas if re.match(r'^(?:i|ii|iii|iv|v|vi|vii|viii)\. ', l)]
        assert len(especialidades) == 8, especialidades
        primeiro = s.index('  - **Art. 4º, caput, inciso II, alínea "i"**')
        ultimo = s.index('- **Art. 4º, caput, inciso III**', primeiro)
        lista_especialidades = '\n'.join(
            f'    - **Marcador {n}** {{#art4_cpt_inc2_alie_mrc{n}}} {l}'
            for n, l in enumerate(especialidades, 1))
        s = s[:primeiro] + lista_especialidades + '\n' + s[ultimo:]
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
        s = nota(s, 'Os anexos II e III citados pertencem ao Decreto nº 2.076/2003.')
    elif chave == '146-2003':
        s = acrescentar_anexos(s, pendente(1, 'Manual de fiscalização ambiental'))
        s = nota(s, 'O SIA publica a aprovação, sem o manual elaborado pela equipe da Portaria IAP 43/2003.')
    elif chave == '146-2006':
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
        s = tabelas_caxias(s, linhas)
        s = re.sub(r'(?m)^data_publicacao:.*\n', '', s)
        s = trocar(s, '[[decreto-lei-federal-9785-1999|', '[[lei-federal-9785-1999|')
        s = nota(s, 'A menção a “Decreto Lei Federal no 9.785/99” foi vinculada à Lei Federal 9.785/1999. A ficha usa ZMUC no Anexo I e ZMUL no Anexo II. Conferir a sigla e os rótulos dos usos na publicação.')
        s = nota(s, 'A ficha indica publicação em 20/01/2006, anterior à assinatura de 06/10/2006. Conferir a data real de publicação.')
    elif chave == '148-2014':
        s = trocar(s, 'data_assinatura: 2014-07-28', 'data_assinatura: 2014-07-28\n'
                   'data_publicacao: 2014-07-30\npublicacao: "Diário Oficial nº 9258, p. 99"')
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
        definicoes = [l for l in linhas if l.startswith(('-SISPASS:', '-CRIADOR AMADOR'))]
        tabela = [l for l in linhas if re.fullmatch(r'(?:\d\d-\d{2,3}|ACIMA DE 100) \d+\s*UPF', l)]
        assert len(definicoes) == 2 and len(tabela) == 12
        s = lista(s, 'art1_cpt', definicoes)
        s = lista(s, 'art3_cpt', ['Numero de pássaros Valor da taxa em UPF'] + tabela)
        s = nota(s, 'A tabela apresenta os valores em caráter excepcional para 2014. As duas primeiras faixas incluem cinco pássaros na ficha e no Diário Oficial. Mantida a sobreposição da publicação.')
    elif chave == '148-2016':
        s = editorial(s, 'Estabelece procedimentos internos para solicitações de viagem, comprovação de deslocamento, relatórios técnicos e prestação de contas.')
    elif chave == '149-2008':
        s = nota(s, 'A ficha repete os incisos I e II do art. 1º e salta diretamente ao art. 3º. Mantida a estrutura do SIA para conferência no Diário Oficial.')
    elif chave == '151-2007':
        s = trocar(s, '[[lei-estadual-1054-1995|', '[[lei-estadual-11054-1995|')
        s = nota(s, 'O parágrafo único cita “Lei estadual nº 1.054/95”. O art. 70 referido integra a Lei Estadual nº 11.054/1995.')
    elif chave == '152-2002':
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
        i = next(i for i, l in enumerate(linhas) if l.startswith('PARECER TÉCNICO'))
        j = linhas.index('ANEXO I', i)
        anexos = bloco('parecer', 'Parecer Técnico nº 014/2002', linhas[i+1:j])
        for n, titulo in enumerate(('Laudos de fitoplâncton e clorofila',
                                     'Portaria IAP nº 36/2002', 'Laudo analítico do laboratório ATM'), 1):
            anexos += pendente(n, f'Anexo do parecer — {titulo}')
        s = separar_assinatura(s, linhas[i-1], anexos)
        s = nota(s, 'O parecer que acompanha a ficha foi separado da assinatura. O SIA só traz os títulos dos três anexos do parecer.')
    elif chave == '152-2016':
        s = trocar(s, 'data_assinatura: 2016-07-25', 'data_assinatura: 2016-07-25\n'
                   'data_publicacao: 2016-07-27\npublicacao: "Diário Oficial nº 9749, p. 60"')
        s = editorial(s, 'Disciplina a execução do licenciamento ambiental pelos municípios aprovados pelo Conselho Estadual do Meio Ambiente e o apoio do IAP.')
    elif chave == '154-2003':
        s = efeito(s, 'altera', [BASE + '72-2003'])
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
        i = next(i for i, l in enumerate(linhas) if l.startswith('ADEMAR CABEÇAS'))
        s = lista(s, 'art2_cpt', linhas[i:i+17])
        s = nota(s, 'O art. 9º prevê derrogação da Portaria 72/2003 sem indicar os dispositivos. Conferir o alcance quando o ato citado for incluído.')
    elif chave == '157-2003':
        s = nota(s, 'O defeso do art. 1º teve período determinado de 15/11/2003 a 29/02/2004. O art. 5º cita a Lei nº 9.059/1995, a conferir na publicação.')
    return s


def main():
    dados = {r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos = {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(chave, s, fila[a], tags)
    alvo = BASE + '120-2004'
    autor = BASE + '149-2008'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    s = efeito(s, 'revogado_por', [autor])
    anterior = 'A ficha do SIA marca o ato como revogado e não identifica o revogador.'
    if anterior in s:
        s = trocar(s, anterior, f'Revogada expressamente pelo art. 3º da [[{autor}#art3]].')
    textos[alvo] = s
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-011',
               {BASE + '225-2004': BASE + '146-2006', BASE + '36-2002': BASE + '152-2002'},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
