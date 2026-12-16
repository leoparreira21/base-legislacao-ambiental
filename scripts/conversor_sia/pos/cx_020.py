"""Revisão reaplicável das portarias IAP do cx-020."""
from cx_003 import bloco, diretriz, modelo, pendente
from cx_007 import separar_assinatura
from cx_008 import acrescentar_anexos
from cx_012 import separar_final
from cx_019 import historico
from lote_sema import RAIZ, campo, consolidar, editorial, efeito, nota, re, revogada, sia, trocar

BASE = 'portaria-iap-'
DADOS = """
308-2018;poluicao-sonora;ilha do mel | ruido | horario
31-2002;licenciamento-ambiental reservatorio;condominio | loteamento | entorno de reservatorio
31-2008;avicultura licenciamento-ambiental;avicultura | licenciamento ambiental
31-2009;fauna;selo amigo da fauna
318-2013;plano-manejo unidade-conservacao;ilha do mel | plano de manejo
33-2006;plano-manejo unidade-conservacao;parque estadual lago azul
33-2011;fiscalizacao multa processo-administrativo;infracao ambiental | suspensao
34-2005;reserva-legal;reserva legal | sisleg | readequacao | realocacao
34-2011;faxinal;faxinal | acordo comunitario
34-2016;unidade-conservacao;bebida alcoolica | visitação
35-2012;armazenamento-temporario licenciamento-ambiental transbordo-residuos;transbordo de residuos | armazenamento temporario
37-2000;reposicao-florestal serflor;palmito | lcqa
39-2008;unidade-conservacao;declaracao de localizacao | certidao | unidade de conservacao
4-2003;;escritorio regional de curitiba
4-2006;unidade-conservacao;ilha do mel | cadastro de visitantes
40-2008;licenciamento-ambiental;ligacao domiciliar | agua | esgoto | energia eletrica
42-2003;licenciamento-ambiental;corredor ferroviario oeste | curitiba
42-2004;;
43-2003;fiscalizacao;manual de fiscalizacao
43-2010;produto-florestal-nao-madeireiro;pinhao | exploracao do pinhao
"""
EMENTAS = {
    '308-2018': 'Regulamenta os horários e as condições de emissão sonora na Ilha do Mel.',
    '4-2003': 'Revoga a Portaria IAP nº 183/1999, que extinguiu o Escritório Regional de Curitiba.',
    '34-2016': 'Disciplina a autorização de consumo de bebidas alcoólicas e os horários de funcionamento em unidades de conservação.',
}
ORIGEM_SISLEG = BASE + '34-2005'
SISLEG = BASE + '233-2004'


def apensar(s, rotulo, texto):
    return separar_assinatura(s, rotulo, texto)


def revisar(chave, s, item, tags, anexos):
    s = campo(s, 'tags', '[' + ', '.join(sorted(tags.split())) + ']')
    if chave in EMENTAS:
        s = editorial(s, EMENTAS[chave])
    if re.search(r'disposiç[õo]es em contr[áa]rio', s, re.I):
        s = nota(s, 'Cláusula genérica de revogação. Conferir incompatibilidades com atos anteriores.')
    if chave in ('31-2008', '35-2012'):
        linhas = sia.campos(sia.baixar(item['link']))['linhas']
    if chave == '31-2008':
        i = next(i for i, l in enumerate(linhas) if l.startswith('Os Projetos de instalações'))
        j = linhas.index('Em papel timbrado do Município')
        a, docs = diretriz(item, 3, 'Projetos de sistemas de controle de poluição ambiental',
                           linhas[i:j], 'Organiza as informações cadastrais, os memoriais e os desenhos exigidos para projetos de controle de poluição em atividades agropecuárias.',
                           'avicultura', 'licenciamento-ambiental')
        anexos.update(docs)
        inicio, fim = linhas.index('ANEXO 5'), linhas.index('ANEXO 6 – A')
        modelos = [(1, 'declaração de dispensa de licença ambiental'), (2, 'cadastro de empreendimento'),
                   (4, 'certidão municipal de uso do solo'), (6, 'termo de responsabilidade IAP e integrador'),
                   ('6a', 'termo de responsabilidade integrador e integrado'), (7, 'relatório de vistoria')]
        a = (''.join(modelo(n, f'ANEXO {n}', t) for n, t in modelos[:2]) + a +
             modelo(4, 'ANEXO 4', modelos[2][1]) + bloco(5, 'ANEXO 5 — Fundamento legal', linhas[inicio+1:fim]) +
             ''.join(modelo(n, f'ANEXO {n}', t) for n, t in modelos[3:]))
        s = apensar(s, '· ANEXO 1 DECLARAÇÃO', a)
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
        s = nota(s, 'As referências legais foram separadas dos modelos. A ficha põe os termos 6 e 6-A em ordem invertida após as referências.')
    elif chave in ('318-2013', '33-2006'):
        planos = ('Plano de Manejo do Parque Estadual da Ilha do Mel',
                  'Plano de Manejo da Estação Ecológica da Ilha do Mel') if chave == '318-2013' else ('Plano de Manejo do Parque Estadual Lago Azul',)
        s = acrescentar_anexos(s, ''.join(pendente(n, p) for n, p in enumerate(planos, 1)))
        s = nota(s, 'A ficha contém o ato de aprovação, com os planos de manejo pendentes de conferência.')
        if chave == '318-2013':
            assinatura = re.search(r'(?m)^data_assinatura: .*$', s)[0]
            s = trocar(s, assinatura, assinatura + '\ndata_publicacao: 2013-12-19\npublicacao: "Diário Oficial nº 9110, p. 621"')
    elif chave == '33-2011':
        for n in (1, 2, 3):
            s = re.sub(rf'(?m)^((?:###### |\*\*)Art\. ){n}0\b', rf'\g<1>{n}º', s)
            s = s.replace(f'{{#art{n}0}}', f'{{#art{n}}}').replace(f'{{#art{n}0_cpt}}', f'{{#art{n}_cpt}}')
        alvos = [BASE + n for n in ('210-2008', '211-2008', '212-2008')]
        s = efeito(s, 'altera', alvos)
        for n, a in zip((210, 211, 212), alvos):
            s = re.sub(rf'(?m)(^\*\*Art\. 1º, caput\*\* .*?){n}/08', rf'\1[[{a}|{n}/08]]', s, count=1)
        s = nota(s, 'A edição nº 8421, de 10/03/2011, p. 32, confirma a numeração 1º a 3º e diverge da data 07/03/2011 do cadastro. O art. 1º suspende a vigência das três portarias.')
        s = campo(s, 'data_publicacao', '2011-03-10')
    elif chave == '34-2005':
        s = s.replace('> Art. 27. As averbações', f'> **Nova redação do [[{SISLEG}#art27|art. 27]]** {{#art1_cpt_alt2}}\n> Art. 27. As averbações')
        s = s.replace('> **Nova redação – Portaria n° 233/2004, art. 14**', f'> **Nova redação do [[{SISLEG}#art14|art. 14]]**')
    elif chave == '35-2012':
        i = next(i for i, l in enumerate(linhas) if l.startswith('DIRETRIZES PARA AVALIAÇÃO'))
        a, docs = diretriz(item, 1, 'Avaliação de armazenamento temporário e transbordo de resíduos sólidos',
                           linhas[i:], 'Reúne os dados cadastrais, os aspectos locacionais e os elementos de avaliação técnica do empreendimento.',
                           'armazenamento-temporario, transbordo-residuos', 'licenciamento-ambiental')
        anexos.update(docs)
        s = separar_final(s, 6, linhas[i-2:i], a)
        s = nota(s, 'As diretrizes foram separadas do art. 6º. A ficha contém sinais de substituição em alguns campos do formulário.')
    elif chave == '39-2008':
        s = apensar(s, 'Anexo I', modelo(1, 'ANEXO I', 'certidão de localização de imóvel'))
        s = re.sub(r'^- O texto cita anexo\(s\).*\n', '', s, flags=re.M)
    elif chave == '4-2003':
        s = nota(s, 'A linha sob a epígrafe resume a Portaria 8/2003, indicada na ficha como revogadora. O corpo da Portaria 4/2003 revoga a 183/1999.')
    elif chave == '4-2006':
        s = acrescentar_anexos(s, pendente(1, 'ANEXO I — Cadastro de turistas, visitantes e usuários'))
    return s


def compilar_sisleg(s, item):
    linhas = sia.campos(sia.baixar(item['link']))['linhas']
    partes = {}
    rotulos = [('“Art. 14. ', '14_cpt', 'Art. 14, caput'),
               ('Art. 27. ', '27_cpt', 'Art. 27, caput'),
               ('I) ', '27_cpt_inc1', 'Art. 27, caput, inciso I'),
               ('II) ', '27_cpt_inc2', 'Art. 27, caput, inciso II'),
               ('§ 1º. ', '27_par1', 'Art. 27, § 1º'),
               ('§ 2º. ', '27_par2', 'Art. 27, § 2º')]
    i = next(i for i, l in enumerate(linhas) if l.startswith('“Art. 14.'))
    for prefixo, id_, rotulo in rotulos:
        texto = next(l[len(prefixo):] for l in linhas[i:] if l.startswith(prefixo))
        parte = f'**{rotulo}** {{#art{id_}}} {texto} #redacao-alterada'
        partes[id_] = ('- ' if '_inc' in id_ else '') + parte
    for n in (14, 27):
        titulo = f'###### Art. {n} {{#art{n}}}'
        redacao = '\n\n'.join(v for k, v in partes.items() if k.startswith(str(n)))
        if n == 27:
            marcadores = [l.removesuffix('”') for l in linhas[i:] if l.startswith('- Nas') or l.startswith('- Nos')]
            redacao += '\n' + '\n'.join(
                f'- **Art. 27, § 2º, marcador {j}** {{#art27_par2_mrc{j}}} {m[2:]}'
                for j, m in enumerate(marcadores, 1))
        redacao += f'\n\n*(Redação dada pelo art. 1º da [[{ORIGEM_SISLEG}#art1]].)*\n\n'
        regex = rf'(?ms)^{re.escape(titulo)}.*?(?=^###### Art\.)'
        s, total = re.subn(regex, lambda _: titulo + f'\n\nAlterações: [[{ORIGEM_SISLEG}#art1]].\n\n' + redacao, s)
        assert total == 1
    s = efeito(s, 'alterado_por', [ORIGEM_SISLEG])
    return historico(s, ORIGEM_SISLEG, 'Arts. 14 e 27', 'Nova redação sobre readequação e realocação da Reserva Legal')


def main():
    dados = {r[0]: r[1:] for r in (l.split(';') for l in DADOS.strip().splitlines())}
    fila = {r['arquivo']: r for r in sia.ler_fila()}
    textos, anexos = {}, {}
    for chave, (tags, _) in dados.items():
        a = BASE + chave
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        textos[a] = revisar(chave, s, fila[a], tags, anexos)
    for a, s in anexos.items():
        (RAIZ / 'normas' / 'anexos' / (a + '.md')).write_text(s, encoding='utf-8')
    alvo = BASE + '245-1998'
    s = (RAIZ / 'normas' / (alvo + '.md')).read_text(encoding='utf-8')
    if '[[portaria-iap-37-2000#art7]]' not in s:
        s = revogada(s, BASE + '37-2000', 'art7', 'Revogação expressa.')
    textos[alvo] = s
    s = (RAIZ / 'normas' / (SISLEG + '.md')).read_text(encoding='utf-8')
    textos[SISLEG] = compilar_sisleg(s, fila[ORIGEM_SISLEG]) if ORIGEM_SISLEG not in s else s
    for n in (210, 211):
        a = BASE + f'{n}-2008'
        s = (RAIZ / 'normas' / (a + '.md')).read_text(encoding='utf-8')
        if '[[portaria-iap-33-2011#art1]]' not in s:
            s = efeito(s, 'alterado_por', [BASE + '33-2011'])
            s = trocar(s, '## Notas de transcrição', '## Histórico de alterações {#historico-alteracoes}\n\n'
                       '| Norma | Dispositivo | Alteração |\n|---|---|---|\n'
                       '| [[portaria-iap-33-2011#art1]] | Toda a portaria | Suspensão da vigência a partir de 10/03/2011 |\n\n'
                       '## Notas de transcrição')
            s = re.sub(r'(?m)^(> \*\*Ementa[^\n]*\n)',
                       r'\1\n> **Vigência:** Suspensa pelo art. 1º da [[portaria-iap-33-2011#art1]].\n', s, count=1)
        textos[a] = s
    consolidar(textos, {BASE + a: d[1] for a, d in dados.items()}, 'cx-020',
               {BASE + a: BASE + r for a, r in (
                   ('223-2017', '308-2018'), ('183-1999', '4-2003'), ('76-2003', '42-2004'))},
               incluidas={BASE + a for a in dados})


if __name__ == '__main__':
    main()
