"""Revisão reaplicável das resoluções SEMA do lote cx-004."""
from lote_sema import (RAIZ, NOTAS, sia, campo, nota, trocar, re, consolidar,
                       editorial, item_numerado, efeito, revogada)

DADOS = """
11-2004;licenciamento-ambiental;;Institui grupo de trabalho para estruturar o Fórum Permanente de Licenciamento Ambiental.
12-2004;fiscalizacao;;Institui grupo de trabalho para investigar a empresa Vega do Sul S.A. e produzir relatório.
13-2003;recursos-hidricos;;Dispõe sobre a composição do Conselho de Chefias da SEMA e grupos de trabalho.
13-2005;laboratorio;laboratorio ambiental | qualificacao de laboratorio;Estabelece critérios para a qualificação de laboratórios ambientais.
14-2005;fiscalizacao;;
14-2006;emissao-atmosferica biomassa;combustao de biomassa | geracao de calor;Concede prazo para a comprovação dos padrões de emissão em atividades de geração de calor e energia por combustão de biomassa.
16-2005;cemiterio licenciamento-ambiental;cemiterio | necrochorume;
16-2006;;;
17-2006;recursos-hidricos;;Cria grupo de trabalho para propor regimento e indicadores de desempenho ambiental por bacia hidrográfica.
18-2004;licenciamento-ambiental validade;;
18-2005;agrotoxico residuo-solido;embalagem de agrotoxico | recebimento de embalagem | devolucao de embalagem;
19-2004;cemiterio licenciamento-ambiental;cemiterio | necrochorume;
19-2005;emissao-atmosferica;secagem de graos | beneficiamento de graos;Concede prazo para a comprovação dos padrões de emissão em atividades de recebimento, beneficiamento e secagem de grãos.
2-2003;;;
2-2005;;;
20-2003;licenciamento-ambiental;;
21-2006;laboratorio;laboratorio ambiental | qualificacao de laboratorio;
22-2004;;;
22-2005;residuo-servico-saude;residuo de servico de saude | plano de gerenciamento de residuos;Concede prazo até 29 de abril de 2007 para o atendimento das exigências relativas aos resíduos dos serviços de saúde.
23-2004;autorizacao-florestal supressao-vegetacao;bracatinga | formulario d | manejo de bracatinga;Institui o formulário D de Informação de Corte com Declaração de Origem para Manejo Florestal de Bracatinga.
"""
BASE = 'resolucao-sema-'
ALVO = BASE + '19-2004'
AUTORA = BASE + '16-2005'
PONTOS = (('art3', 1), ('art4_cpt_inc7_alie', 2), ('art4_par1_alic', 3))


def compilar(s, t):
    t = efeito(t, 'altera', [ALVO])
    antigo = 'Resolução 019/2004 - SEMA'
    for id, n in PONTOS:
        prefixo = f'{{#art{n}_cpt}}'
        linha = next(l for l in t.splitlines() if prefixo in l)
        t = trocar(t, linha, linha.replace(antigo, f'[[{ALVO}#{id}|{antigo}]]'))
    s = efeito(s, 'alterado_por', [AUTORA])
    s = trocar(s, '\nfonte:', '\ntexto: compilado (atualizado até a Resolução SEMA 16/2005)\nfonte:')
    texto = re.search(r'^> “Art\. 3º (.*?)^###### Art\. 2º', t, re.M|re.S)[1]
    linhas = [l.removeprefix('> ').strip('”') for l in texto.splitlines() if l.startswith('> ')]
    inicio = texto.splitlines()[0]
    remissao = f'*(Redação dada pelo [[{AUTORA}#art1|art. 1º da Resolução SEMA 16/2005]])*'
    artigo = f'###### Art. 3º {{#art3}}\n\nAlterações: nova redação e inclusão do inciso III.\nTags: #redacao-alterada\n\n'
    artigo += f'**Art. 3º, caput** {{#art3_cpt}} {inicio} {remissao}\n'
    incisos = [l for l in linhas if re.match(r'^I{1,3} - ', l)]
    assert len(incisos) == 3, linhas
    for i, linha in enumerate(incisos, 1):
        romano, teor = linha.split(' - ', 1)
        marca = f' #incluido *(Incluído pelo [[{AUTORA}#art1|art. 1º da Resolução SEMA 16/2005]])*' if i == 3 else ''
        artigo += f'- **Art. 3º, caput, inciso {romano}** {{#art3_cpt_inc{i}}} {teor}{marca}\n'
    s = re.sub(r'^###### Art\. 3º .*?(?=^###### Art\. 4)', lambda _: artigo + '\n', s, flags=re.M|re.S)
    for id, n in PONTOS[1:]:
        letra = id[-1]
        teor = re.search(rf'^> {letra}\) (.+?)”\s*$', t, flags=re.M)[1]
        linha = next(l for l in s.splitlines() if '{#' + id + '}' in l)
        s = trocar(s, linha, linha.split('} ', 1)[0] + f'}} #redacao-alterada {teor} *(Redação dada pelo [[{AUTORA}#art{n}|art. {n}º da Resolução SEMA 16/2005]])*')
    marco = next(l for l in s.splitlines() if '{#art4}' in l)
    s = trocar(s, marco, marco + '\n\nAlterações: nova redação da alínea “e” do inciso VII e da alínea “c” do § 1º.')
    s = trocar(s, NOTAS, '## Histórico de alterações {#historico-alteracoes}\n\n'
               '| Norma | Dispositivo | Efeito |\n|---|---|---|\n'
               f'| [[{AUTORA}#art1]] | Art. 3º | Nova redação e inclusão do inciso III. |\n'
               f'| [[{AUTORA}#art2]] | Art. 4º, VII, e | Nova redação. |\n'
               f'| [[{AUTORA}#art3]] | Art. 4º, § 1º, c | Nova redação. |\n\n' + NOTAS)
    return s, t


def revisar(a, s, item, dados):
    tags, ambito, ementa = dados
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    s = item_numerado(s)
    if ementa:
        s = editorial(s, ementa)
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula de revogação genérica. Conferir incompatibilidades antes de aplicá-la a atos específicos.')
    chave = a.removeprefix(BASE)
    if chave == '12-2004':
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
        i = linhas.index('NOME ENTIDADE')
        j = next(j for j in range(i+1,len(linhas)) if linhas[j].startswith('2. Estabelecer'))
        tabela = '\n'.join(f'- **Composição, linha {k}** {{#disposicao1_tab1_lin{k}}} {l}'
                           for k, l in enumerate(linhas[i+1:j], 1))
        s = re.sub(r'(^\*\*Assinaturas\*\* [^\n]+?Recursos Hídricos) – NOME ENTIDADE[^\n]*$', r'\1', s, flags=re.M)
        s = trocar(s, '\n**Item 2**', '\nNome e entidade\n\n' + tabela + '\n\n**Item 2**')
        s = nota(s, 'A ficha duplica os itens 2 e 3, o fecho e a assinatura antes e depois da composição. Mantida uma ocorrência de cada.')
    elif chave == '14-2005':
        linha = next(l for l in s.splitlines() if '{#art1_cpt}' in l)
        cab, *partes = linha.split(' • ')
        novo = '\n'.join(f'- **Art. 1º, marcador {i}** {{#art1_cpt_mrc{i}}} {t}' for i,t in enumerate(partes,1))
        assert len(partes) == 5
        s = trocar(s, linha, cab + '\n' + novo)
    elif chave == '18-2004':
        s = s.replace(' – ANEXO I – RESOLUÇÃO 018/04 – SEMA/IAP', '')
        s = trocar(s, '## Relação com outras normas', '### ANEXO I {#anexo1}\n\n**Prazos de validade** #anexo-pendente\n\n'
                   'O SIA exibe apenas o título do quadro.\n\n## Relação com outras normas')
        s = nota(s, 'A ficha cita a Lei Estadual 13.245 de 07/01/2002, provável referência à Lei 13.425/2002. Indica 27/07/1998 para a Resolução SEMA 31/1998, de 24/08/1998.')
    elif chave == '19-2004':
        s = efeito(s, 'revoga', [BASE + '27-2003'])
        s = trocar(s, 'Resolução 027/03 - SEMA, de 08 de agosto de 2003', f'[[{BASE}27-2003|Resolução 027/03 - SEMA, de 08 de agosto de 2003]]')
        s = nota(s, 'A remissão revogatória informa 08/08/2003. A fila data a Resolução 27/2003 de 05/08/2003.')
        l = next(l for l in s.splitlines() if '{#art4_cpt_inc7_alib}' in l)
        cab, quadro = l.split('Cemitérios implantados até', 1)
        linhas = re.findall(r'(Cemitérios implantados .*?) (Amostragem \w+)', 'Cemitérios implantados até' + quadro)
        assert len(linhas) == 3
        s = trocar(s, l, cab.rstrip() + '\n' + '\n'.join(
            f'- **Art. 4º, quadro, linha {i}** {{#art4_tab1_lin{i}}} {t} | {f}' for i,(t,f) in enumerate(linhas,1)))
    elif chave == '21-2006':
        s = efeito(s, 'revoga', [BASE + '13-2005'])
        s = trocar(s, 'Resolução 013/05-SEMA', f'[[{BASE}13-2005|Resolução 013/05-SEMA]]')
        linha = next(l for l in s.splitlines() if '{#art10_cpt}' in l)
        antes, formula = linha.split(' Custo =', 1)
        s = trocar(s, linha, antes + '\n\nCusto =' + formula.replace(' Onde:', '\n\nOnde:').replace(' N =', '\n\nN =').replace(' A =', '\n\nA ='))
    elif chave == '22-2005':
        s = s.replace('Resolução 358/2005 - CONAMA', '[[resolucao-conama-358-2005|Resolução 358/2005 - CONAMA]]')
    elif chave == '23-2004':
        for letra in 'abc':
            s = s.replace(f'{{#art5_cpt_ali{letra}-dup2}}', f'{{#art5_cpt_alif_ali{letra}}}')
        s = re.sub(r'^- Conferência automática do parser: .*\n', '', s, flags=re.M)
        s = trocar(s, '## Relação com outras normas', '### ANEXO I {#anexo1}\n\nModelo de formulário D — Informação de Corte com Declaração de Origem para Manejo Florestal de Bracatinga.\n\n## Relação com outras normas')
        s = nota(s, 'As letras a a c após a alínea f do art. 5º são sua sublista documental. O formulário D não aparece na ficha do SIA.')
    if chave in ('14-2005', '19-2004', '21-2006'):
        s = re.sub(r'^- \d+ parágrafo\(s\) sem marcador.*\n', '', s, flags=re.M)
    return s


def main():
    dados = {BASE + r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos = {}
    for a, d in dados.items():
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(a, s, fila[a], d)
    textos[ALVO], textos[AUTORA] = compilar(textos[ALVO], textos[AUTORA])
    a = BASE + '13-2005'
    textos[a] = revogada(textos[a], BASE+'21-2006', 'art31', 'Mantida a transcrição histórica.')
    a = BASE + '14-2006'
    textos[a] = revogada(textos[a], BASE+'25-2006', 'art1', 'O cadastro e a ementa da resolução revogadora registram o cancelamento.')
    consolidar(textos, {a:d[1] for a,d in dados.items()}, 'cx-004', {BASE+'27-2003':ALVO})


if __name__ == '__main__':
    main()
