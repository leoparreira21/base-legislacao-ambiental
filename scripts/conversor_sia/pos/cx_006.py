"""Revisão das resoluções SEMA do cx-006."""
from lote_sema import (RAIZ, NOTAS, sia, campo, nota, trocar, re, consolidar,
                       editorial, item_numerado, efeito, revogada, ler)

BASE = 'resolucao-sema-'
DADOS = """
34-2003;auditoria;auditoria ambiental compulsoria;Inclui representante da OAB na Câmara Técnica da Auditoria Ambiental Compulsória.
34-2006;autorizacao-florestal mata-atlantica;mata atlantica | vegetacao primaria | vegetacao secundaria;
35-2003;mata-atlantica;palmito nativo | producao de palmito;Institui grupo de trabalho para propor política estadual de produção sustentada de palmito nativo.
35-2004;agrotoxico licenciamento-ambiental;armazenamento de agrotoxico | armazenadora de agrotoxico;
35-2006;autorizacao-florestal mata-atlantica;mata atlantica | autorizacao florestal;
37-2003;auditoria;auditoria ambiental compulsoria;Corrige o nome de representante da SEAB na Câmara de regulamentação da Auditoria Ambiental Compulsória.
37-2006;;;
38-2004;restauracao-ecologica;programa mata ciliar | nucleo gerencial;
4-1995;rppn unidade-conservacao;rppn | reserva particular do patrimonio natural;
40-2003;;;
40-2004;mata-atlantica unidade-conservacao;reserva da biosfera da mata atlantica | cerbma;Altera a composição do Comitê Estadual da Reserva da Biosfera da Mata Atlântica.
44-2003;;;
45-2003;;;
48-2003;residuo-solido;;
5-2001;mineracao licenciamento-ambiental;mineracao | licenciamento de empreendimento minerario;
8-2004;;;
8-2006;zona-costeira;conselho de desenvolvimento do litoral | crea;
9-2004;;;
"""


def relacionar(s, chave, *numeros):
    return efeito(s, chave, [BASE+n for n in numeros])


def revisar(a,s,dados):
    tags, _, ementa = dados
    s = campo(s,'tags','['+', '.join(sorted(tags.split()))+']')
    s = item_numerado(s)
    if ementa:
        s = editorial(s,ementa)
    if re.search(r'disposiç[õo]es em contr[áa]rio',s,re.I):
        s = nota(s,'Cláusula de revogação genérica. Conferir incompatibilidades antes de aplicá-la a atos específicos.')
    chave = a.removeprefix(BASE)
    if chave in ('34-2003','37-2003'):
        s = relacionar(s,'altera','30-2003')
        s = nota(s,'O ato modifica a composição da [[resolucao-sema-30-2003|Câmara Técnica criada pela Resolução SEMA 30/2003]].')
    elif chave == '34-2006':
        s = revogada(s, BASE+'35-2006','art1','O ato revogador está datado do mesmo dia.')
    elif chave == '35-2006':
        s = relacionar(s,'revoga','32-2006','34-2006')
        s = s.replace('Revogar as Resoluções nºs. 032/06 e 034/06.', 'Revogar as Resoluções nºs. [[resolucao-sema-32-2006|032/06]] e [[resolucao-sema-34-2006|034/06]].')
    elif chave == '35-2003':
        linha = next(l for l in s.splitlines() if '{#art1_cpt}' in l)
        partes = linha.split(' • ')
        assert len(partes) == 12
        s = trocar(s,linha,partes[0]+'\n'+'\n'.join(
            f'- **Art. 1º, marcador {i}** {{#art1_cpt_mrc{i}}} {t}' for i,t in enumerate(partes[1:],1)))
        s = re.sub(r'^- \d+ parágrafo\(s\) sem marcador.*\n','',s,flags=re.M)
    elif chave == '4-1995':
        s = efeito(s,'regulamenta',['decreto-estadual-4262-1994'])
        s = trocar(s,'## Relação com outras normas',
                   '### ANEXO I {#anexo1}\n\nModelo de requerimento de registro de RPPN.\n\n'
                   '### ANEXO II {#anexo2}\n\nModelo de termo para averbação de RPPN.\n\n## Relação com outras normas')
        s = nota(s,'O art. 1º e o art. 3º identificam os dois modelos, sem reproduzi-los na ficha.')
    elif chave == '40-2004':
        s = relacionar(s,'altera','17-1999','8-2000')
        for texto, numero in [('Resolução n. 017/1999 – SEMA','17-1999'),('Resolução n. 008/2000 – SEMA','8-2000')]:
            s = s.replace(texto,f'[[{BASE}{numero}|{texto}]]',1)
    elif chave == '5-2001':
        s = re.sub(r'^data_(?:assinatura|publicacao): 2001-01-01\n','',s,flags=re.M)
        s = re.sub(r'^# Resolução SEMA nº 5, de 1 de janeiro de 2001', '# Resolução SEMA nº 5/2001', s, flags=re.M)
        s = nota(s,'O próprio cadastro não confirma a data de assinatura e publicação. Excluída a data indicativa de 1º de janeiro dos metadados.')
    elif chave == '8-2006':
        s = relacionar(s,'altera','3-2006')
        s = s.replace('Resolução nº 003/2006-SEMA', '[[resolucao-sema-3-2006|Resolução nº 003/2006-SEMA]]',1)
    return s


def historico(s, linhas):
    achado = re.search(r'^## Histórico de alterações[^\n]*\n\n\|[^\n]*\n\|[^\n]*\n',s,re.M)
    if achado:
        return s[:achado.end()] + linhas + s[achado.end():]
    return trocar(s,NOTAS,'## Histórico de alterações {#historico-alteracoes}\n\n'
                 '| Norma | Dispositivos | Efeito |\n|---|---|---|\n' + linhas + '\n' + NOTAS)


def main():
    dados = {BASE+r[0]:r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    def ler_ato(a):
        return (RAIZ/'normas'/(a+'.md')).read_text(encoding='utf-8')
    textos = {a:revisar(a,ler_ato(a),d) for a,d in dados.items()}
    a = BASE+'31-1998'
    s = ler_ato(a)
    alteracoes = set(re.findall(r'\[\[([^\]]+)\]\]',ler(s,'alterado_por'))) | {BASE+'5-2001'}
    s = efeito(s,'alterado_por',alteracoes)
    s = historico(s,'| [[resolucao-sema-5-2001#art1]] | Arts. 116, 117, 119, 120 e 121 | Alterados em 2001. Os dispositivos foram revogados em 2020. |\n')
    textos[a] = s

    a = BASE+'32-2006'
    s = ler_ato(a)
    s = revogada(s,BASE+'35-2006','art1','A Resolução SEMA 34/2006 também registra sua revogação.')
    textos[a] = relacionar(s,'revogado_por','34-2006','35-2006')

    a = BASE+'30-2003'
    s = ler_ato(a)
    s = relacionar(s,'alterado_por','32-2003','34-2003','37-2003')
    s = trocar(s,'Ricardo Lorenzon Empresa Paranaense de Assistência Técnica e Extensão Rural - EMATER',
               '#redacao-alterada ANTÔNIO RICARDO LORENZON — Empresa Paranaense de Assistência Técnica e Extensão Rural – EMATER, Secretaria de Estado da Agricultura e do Abastecimento – SEAB. *(Retificado pela [[resolucao-sema-37-2003|Resolução SEMA 37/2003]])*')
    trecho = next(l for l in s.splitlines() if '{#disposicao6}' in l)
    s = trocar(s,trecho,trecho + '\n\n- **Composição, membro incluído** {#disposicao1_mrc1} #incluido Advogada MARLENE ZANNIN, representante da Ordem dos Advogados do Brasil. *(Incluída pela [[resolucao-sema-34-2003|Resolução SEMA 34/2003]])*')
    s = trocar(s,'\nfonte:','\ntexto: compilado (composição atualizada até a Resolução SEMA 37/2003)\nfonte:')
    textos[a] = historico(s,'| [[resolucao-sema-34-2003]] | Composição | Inclui representante da OAB. |\n'
                          '| [[resolucao-sema-37-2003]] | Composição | Corrige o nome do representante da SEAB. |\n')
    consolidar(textos,{a:d[1] for a,d in dados.items()},'cx-006',incluidas=dados)


if __name__ == '__main__':
    main()
