"""Revisão das resoluções SEMA do cx-005."""
from lote_sema import (RAIZ, NOTAS, sia, campo, nota, trocar, re, consolidar,
                       editorial, item_numerado, efeito, revogada)
from cx_003 import bloco

BASE = 'resolucao-sema-'
DADOS = """
24-2003;risco-ambiental;zona de risco ambiental;Determina o cadastramento das zonas de risco ambiental pelas regionais da SEMA, do IAP e da SUDERHSA.
24-2004;fiscalizacao;;Define a composição e o prazo do grupo de trabalho sobre a empresa Vega do Sul S.A.
24-2006;bacia-hidrografica recursos-hidricos;bacia hidrografica | escritorio regional | gestao de aguas;
25-2003;;;
25-2004;fauna;confauna | conselho de protecao a fauna;Cria grupo de trabalho para implementar o Conselho Estadual de Proteção à Fauna.
25-2006;emissao-atmosferica biomassa;combustao de biomassa | geracao de calor;
26-2003;publicidade;;
26-2004;drenagem;tubo de concreto | doacao de tubo;
28-1998;especie-exotica restauracao-ecologica app;substituicao de floresta | floresta homogenea | especie exotica | mata ciliar;
28-2003;unidade-conservacao;parque estadual vila velha | visita ao parque;
28-2006;bacia-hidrografica recursos-hidricos;proagua nacional;Institui grupo de trabalho para acompanhar a elaboração do PROÁGUA Nacional.
282003-2003;unidade-conservacao;sistema estadual de unidades de conservacao;Institui grupo de trabalho para propor o Sistema Estadual de Unidades de Conservação.
30-2003;auditoria;auditoria ambiental compulsoria;Cria Câmara Técnica para propor a regulamentação da Auditoria Ambiental Compulsória.
30-2006;fiscalizacao;;
32-2006;autorizacao-florestal mata-atlantica;supressao de vegetacao | mata atlantica | autorizacao florestal;
322003-2003;risco-ambiental;zona de risco ambiental;Determina o aprofundamento do cadastro de zonas de risco ambiental.
33-2004;fiscalizacao;;Altera a composição do grupo de trabalho sobre a empresa Vega do Sul S.A.
33-2006;zona-costeira;municipio do litoral | litoral do parana;
"""


def revisar(a, s, item, dados):
    tags, _, ementa = dados
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    s = item_numerado(s)
    if ementa:
        s = editorial(s, ementa)
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula de revogação genérica. Conferir incompatibilidades antes de aplicá-la a atos específicos.')
    chave = a.removeprefix(BASE)
    if chave == '24-2004':
        s = s.replace('Resolução nº 012/04 - SEMA', '[[resolucao-sema-12-2004#disposicao1|Resolução nº 012/04 - SEMA]]', 1)
        s = efeito(s, 'alterado_por', [BASE + '30-2004', BASE + '33-2004', BASE + '36-2004'])
        s = trocar(s, '\nfonte:', '\ntexto: compilado (composição atualizada pela Resolução SEMA 33/2004)\nfonte:')
        s = trocar(s, 'Maria da Graça Branco Patza IAP', '#redacao-alterada SAMUEL GOMES CHAGAS — técnico do Escritório Regional do Instituto Ambiental do Paraná de Paranaguá – ERLIT. *(Substituição pelo [[resolucao-sema-33-2004#disposicao1|item 1 da Resolução SEMA 33/2004]])*')
        s = trocar(s, NOTAS, '## Histórico de alterações {#historico-alteracoes}\n\n'
                   '| Norma | Dispositivo | Efeito |\n|---|---|---|\n'
                   '| [[resolucao-sema-33-2004#disposicao1]] | Composição | Substitui Maria da Graça Branco Patza por Samuel Gomes Chagas. |\n\n' + NOTAS)
        s = nota(s, 'As Resoluções 30/2004 e 36/2004 prorrogaram o prazo. Conferir as redações quando os atos entrarem na base.')
    elif chave == '24-2006':
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
        limites = [i for i,l in enumerate(linhas) if re.match(r'ANEXO [IVX][IVX]* - ', l)] + [len(linhas)]
        assert len(limites) == 6
        partes = [bloco(n, linhas[i], linhas[i+1:j]) for n,(i,j) in enumerate(zip(limites, limites[1:]),1)]
        s = re.sub(r'(^\*\*Assinaturas\*\* [^\n]+?Instituto Ambiental do Paraná) – ANEXO I[^\n]*', r'\1', s, flags=re.M)
        s = trocar(s, '## Relação com outras normas', ''.join(partes) + '## Relação com outras normas')
        s = re.sub(r'^- O texto cita anexo\(s\).*\n','',s,flags=re.M)
        for n in (5,6):
            linha = next(l for l in s.splitlines() if f'{{#art{n}_cpt}}' in l)
            inicio = next(i for i,l in enumerate(linhas) if l.startswith(f'Art. {n}º.'))
            fim = next(j for j in range(inicio+1,len(linhas)) if linhas[j].startswith('Art.'))
            cab = linha.split(' Servidor Instituição')[0]
            nomes = '\n'.join(f'- **Art. {n}º, quadro, linha {i}** {{#art{n}_tab1_lin{i}}} {l}'
                              for i,l in enumerate(linhas[inicio+2:fim],1))
            s = trocar(s, linha, cab + '\n\nServidor e instituição\n\n' + nomes)
        s = nota(s, 'Os cinco anexos constam no SIA após as assinaturas. As linhas de quadro foram preservadas na ordem do HTML. Conferir o alinhamento de colunas com a publicação.')
    elif chave == '25-2006':
        s = efeito(s,'revoga',[BASE+'14-2006'])
        s = s.replace('Resolução 014/06-SEMA de 29 de março de 2006', '[[resolucao-sema-14-2006|Resolução 014/06-SEMA de 29 de março de 2006]]')
        s = s.replace('Resolução 041/02-SEMA', '[[resolucao-sema-41-2002|Resolução 041/02-SEMA]]',1)
    elif chave == '28-1998':
        revogador = 'resolucao-sedest-27-2021'
        caminho = RAIZ / 'normas' / (revogador + '.md')
        if caminho.is_file():
            frontmatter = caminho.read_text(encoding='utf-8').split('\n---\n', 1)[0]
            if re.search(r'^revoga: .*\[\[resolucao-sema-28-1998\]\]', frontmatter, re.M):
                s = revogada(s, revogador, 'art13', 'Revogação expressa.')
        s = nota(s, 'Conferir a sobreposição com a Portaria IAP 221/2012, sobre substituição de florestas exóticas em APP.')
    elif chave == '32-2006':
        s = revogada(s, BASE+'34-2006', 'art1', 'O cadastro do SIA registra a revogação.')
    elif chave in ('282003-2003','322003-2003'):
        n = chave[:2]
        s = campo(s,'norma',f'Resolução SEMA nº {n}/2003')
        s = campo(s,'numero',n)
        s = re.sub(r'^# Resolução SEMA nº \d+', f'# Resolução SEMA nº {n}', s, flags=re.M)
        s = nota(s, 'O SIA tem dois atos distintos com a mesma epígrafe de número e ano. Preservado o identificador da fila para distinguir os dois textos.')
        if n == '28':
            s = s.replace('lei-federal-9985-2002','lei-federal-9985-2000')
            s = nota(s, 'O texto cita a Lei Federal 9.985/2002. O link aponta para a Lei Federal 9.985/2000, que instituiu o SNUC.')
        if n == '32':
            s = s.replace('Resolução No. 024/03 – SEMA', '[[resolucao-sema-24-2003|Resolução No. 024/03 – SEMA]]')
    elif chave == '30-2003':
        s = efeito(s, 'alterado_por', [BASE+'32-2003',BASE+'34-2003',BASE+'37-2003'])
        s = nota(s, 'O SIA registra retificação pela 32/2003 e alterações pelas 34/2003 e 37/2003. Conferir a epígrafe e o objeto da retificação, pois a fila associa a 32/2003 a outro ato.')
    elif chave == '33-2004':
        s = efeito(s,'altera',[BASE+'24-2004'])
        s = s.replace('Resolução nº 024/04 - SEMA', '[[resolucao-sema-24-2004#disposicao4|Resolução nº 024/04 - SEMA]]', 1)
    elif chave in ('28-2006','33-2006'):
        linha = next(l for l in s.splitlines() if '{#art1_cpt}' in l)
        partes = re.split(r' [•·] ',linha)
        s = trocar(s,linha,partes[0]+'\n'+'\n'.join(
            f'- **Art. 1º, marcador {i}** {{#art1_cpt_mrc{i}}} {t}' for i,t in enumerate(partes[1:],1)))
    return s


def main():
    dados = {BASE+r[0]:r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']:r for r in sia.ler_fila()}
    textos = {a:revisar(a,(RAIZ/'normas'/(a+'.md')).read_text(encoding='utf-8'),fila[a],d)
              for a,d in dados.items()}
    consolidar(textos,{a:d[1] for a,d in dados.items()},'cx-005')


if __name__ == '__main__':
    main()
