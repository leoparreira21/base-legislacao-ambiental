"""Revisão reaplicável das portarias IAP do cx-007."""
from lote_sema import (RAIZ, sia, campo, nota, trocar, re, consolidar,
                       editorial, efeito, revogada)
from cx_003 import bloco, modelo, pendente

BASE = 'portaria-iap-'
DADOS = """
1-2003;balneabilidade pesca;reservatorio de alagados | banho | pesca;
10-2007;unidade-conservacao;parque estadual vila velha | ingresso | visitacao;
100-1999;reserva-legal app;sisleg | reserva florestal legal | agrupamento de municipios;
100-2003;zoneamento licenciamento-ambiental;salto osorio | salto santiago | zoneamento de reservatorio;
100-2005;auditoria;auditoria ambiental compulsoria;
100-2006;unidade-conservacao;vila rica do espirito santo | plano de manejo;
101-2014;licenciamento-ambiental compensacao-reserva-legal;eixo modal de paranagua | poligono do eixo modal;
102-2015;autorizacao-florestal;;
103-2006;unidade-conservacao;estacao ecologica do guaraguacu | plano de manejo;
103-2007;apa unidade-conservacao;apa de guaratuba | plano de manejo;
103-2009;;;
104-2017;zoneamento;taquarucu | zoneamento de reservatorio;
105-2008;compensacao-reserva-legal;sisleg | compensacao de reserva legal;
107-2004;reposicao-florestal;serflor | projeto tecnico de reflorestamento | reposicao florestal;
108-2007;autorizacao-florestal;manejo de bracatinga | bracatingal;
11-2010;residuo-solido;residuo solido urbano | londrina | deposito municipal;
11-2012;unidade-conservacao;icms ecologico | fator de conservacao | categoria de manejo;
110-2007;pesca fauna;baia de guaratuba | pesca com rede;
"""


def separar_assinatura(s, inicio, anexos):
    s = re.sub(r'(^\*\*Assinaturas\*\* [^\n]*?) – ' + re.escape(inicio) + r'[^\n]*$', r'\1', s, flags=re.M)
    return trocar(s, '## Relação com outras normas', anexos + '## Relação com outras normas')


def tabela_zoneamento(linhas):
    i = linhas.index('ANEXO I DA PORTARIA IAP Nº 100/2003')
    j = linhas.index('ANEXO II DA PORTARIA IAP Nº 100/2003')
    k = linhas.index('LEGENDA:', i)
    saida = ['### ANEXO I — ' + linhas[i+1] + ' {#anexo1}', '']
    for n,l in enumerate(linhas[i+3:k],1):
        uso,*zs = l.split()
        assert len(zs)==6
        colunas=' | '.join(f'Z{c}: {v}' for c,v in enumerate(zs,1))
        saida.append(f'- **Anexo I, tabela 1, linha {n}** {{#anexo1_tab1_lin{n}}} Uso: {uso} | {colunas}')
    saida += ['', bloco('1-legenda', 'Legenda do Anexo I', linhas[k+1:j]).replace(' {#anexo1-legenda}', ' {#legenda-anexo1}')]
    saida += ['### ANEXO II — ' + linhas[j+1] + ' {#anexo2}', '']
    rotulos = ('Zona','TOM (%)','TIM (%)','CAM','AM (pavimentos)','RM (m)','AfM (m)','TML (m)','S (m²)')
    fim = linhas.index('LEGENDA:', j)
    registros = []
    for l in linhas[j+3:fim]:
        if l.startswith('Z'):
            registros.append(l)
        else:
            registros[-1] += ' ' + l
    for n,registro in enumerate(registros,1):
        m = re.fullmatch(r'(Z\d) (\d+) (\d+) ([\d.,]+) (I – 02 II – 03 III - 04|\d+) ([\d.,]+) ([\d.,]+) ([\d.,]+) (.+)',registro)
        assert m, registro
        valores = ' | '.join(f'{r}: {v}' for r,v in zip(rotulos,m.groups()))
        saida.append(f'- **Anexo II, tabela 1, linha {n}** {{#anexo2_tab1_lin{n}}} {valores}')
    saida += ['', bloco('2-legenda','Legenda do Anexo II',linhas[fim+1:]).replace(' {#anexo2-legenda}', ' {#legenda-anexo2}')]
    return '\n'.join(saida)+'\n'


def marcadores(s, pai, separador, total):
    l=next(l for l in s.splitlines() if f'{{#{pai}}}' in l)
    cab,*itens=l.split(separador)
    assert len(itens)==total,(pai,len(itens))
    return trocar(s,l,cab+'\n'+'\n'.join(f'- **Marcador {i}** {{#{pai}_mrc{i}}} {t}' for i,t in enumerate(itens,1)))


def revisar(a,s,item,dados):
    tags,_,ementa=dados
    s=campo(s,'tags','['+', '.join(sorted(tags.split()))+']')
    if ementa:s=editorial(s,ementa)
    chave=a.removeprefix(BASE)
    if re.search(r'disposiç[õo]es em contr[áa]rio',s,re.I):
        s=nota(s,'Cláusula genérica de revogação. Conferir incompatibilidades antes de aplicá-la a atos específicos.')
    if chave=='1-2003':
        s=revogada(s,BASE+'131-2003','art1','A revogação consta da ficha do SIA e da ementa da norma revogadora na fila.')
    elif chave=='10-2007':
        for art in (2,3,4,5):
            l=next(l for l in s.splitlines() if f'{{#art{art}_cpt}}' in l)
            total=l.count(' - ')
            if total: s=marcadores(s,f'art{art}_cpt',' - ',total)
    elif chave=='100-1999':
        linhas=sia.campos(sia.baixar(item['link']))['linhas']
        i=linhas.index('ANEXO II')
        anexos=modelo(1,'ANEXO I','formulário SISLEG 1')
        partes=['### ANEXO II — Agrupamento de municípios {#anexo2}','']
        grupo=indice=0
        for l in linhas[i+2:]:
            if l.startswith('GRUPO '):
                grupo+=1
                partes+=['','#### '+l,'']
            else:
                for cidade in l.split(' | '):
                    indice+=1
                    partes.append(f'- **Anexo II, linha {indice}** {{#anexo2_lin{indice}}} {cidade}')
        assert grupo, grupo
        s=separar_assinatura(s,'ANEXO I',anexos+'\n'.join(partes)+'\n\n')
        s=nota(s,'O art. 19 anula o ato anterior de mesmo número, publicado em 15/07/1999. A ficha atual é da publicação de 06/08/1999. Os municípios do Anexo II foram separados dentro de cada grupo.')
    elif chave=='100-2003':
        linhas=sia.campos(sia.baixar(item['link']))['linhas']
        s=separar_assinatura(s,'ANEXO I DA PORTARIA',tabela_zoneamento(linhas))
        s=revogada(s,BASE+'183-2003','art1','A ficha do SIA identifica o revogador.')
        s=nota(s,'O art. 14 aparece duas vezes na ficha. As tabelas mencionam Salto Osório e Salto Santiago em títulos diferentes. Conferir o reservatório aplicável e as remissões antes de usar os parâmetros.')
    elif chave in ('100-2006','103-2006','103-2007'):
        s=marcadores(s,'art4_cpt' if chave=='103-2007' else 'art3_cpt',' · ',6)
    elif chave=='101-2014':
        s=nota(s,'A ficha imprime “Art. 10” e “Art. 20”. Numeração preservada para conferência no Diário Oficial.')
    elif chave=='103-2009':
        s=efeito(s,'altera',[BASE+'99-2009'])
        s=nota(s,'A retificação incide sobre o art. 1º da Portaria 99/2009, ainda fora da base.')
    elif chave=='105-2008':
        s=nota(s,'O art. 2º repete o inciso V. Mantidos o rótulo e a ordem da ficha.')
    elif chave=='108-2007':
        s=trocar(s,'## Relação com outras normas',modelo(1,'ANEXO I','declaração para autorização de manejo da bracatinga')+'## Relação com outras normas')
        s=nota(s,'O modelo é mencionado no art. 5º. A ficha do SIA não reproduz seu texto.')
    elif chave=='11-2010':
        s=nota(s,'O art. 8º fixa validade de 12 meses, prorrogável. Confirmar se houve prorrogação. O art. 6º contém sublistas com letras repetidas na reconstrução do SIA.')
    elif chave=='11-2012':
        linhas=sia.campos(sia.baixar(item['link']))['linhas']
        pontos=[i for i,l in enumerate(linhas) if re.match('ANEXO (I|II|III) DA PORTARIA',l)]
        assert len(pontos)==3,pontos
        i,j,k=pontos
        anexos=bloco(1,'ANEXO I — Conceitos técnicos e legais',linhas[i+1:j])+bloco(2,'ANEXO II — Fatores de conservação básicos',linhas[j+1:k])+modelo(3,'ANEXO III','Relatório de Atividades Municipais na Área Ambiental')
        s=re.sub(r'^## ANEXO I.*?(?=^## Relação com outras normas)',lambda _:anexos,s,flags=re.M|re.S)
        s=nota(s,'Os artigos no Anexo I são trechos citados da Lei 9.985/2000. No Anexo II, o SIA perde a posição de células vazias e mescladas. Conferir colunas e valores com a publicação antes de aplicar os fatores.')
    elif chave=='110-2007':
        s=trocar(s,'## Relação com outras normas',pendente(1,'ANEXO I — Mapa dos pontos na Baía de Guaratuba')+'## Relação com outras normas')
        s=nota(s,'O mapa referido no art. 1º, § 3º, está ausente da ficha. As coordenadas foram preservadas como aparecem no § 2º.')
    if chave in ('100-1999','100-2003','108-2007'):
        s=re.sub(r'^- O texto cita anexo\(s\).*\n','',s,flags=re.M)
    return s


def main():
    dados={BASE+r[0]:r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila={r['arquivo']:r for r in sia.ler_fila()}
    textos={a:revisar(a,(RAIZ/'normas'/(a+'.md')).read_text(encoding='utf-8'),fila[a],d)
             for a,d in dados.items()}
    consolidar(textos,{a:d[1] for a,d in dados.items()},'cx-007',
               {BASE+'15-2004':BASE+'10-2007',BASE+'201-2001':BASE+'100-2003',BASE+'62-2015':BASE+'102-2015'})


if __name__=='__main__':
    main()
