# Edições manuais do lote pr-003 (últimos itens de prioridade 1 da fonte legislacao-pr).
# Uso: python scripts/conversor_sia/portal.py <lote> --forcar && python scripts/conversor_sia/pos/sia_008.py
# Compila (nota) o Decreto 4.475/2005 no 2.458/2000; rodar uma vez só sobre o 2.458 (restaurar do git antes de repetir).
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

# 5793/2016: as revogações são dos incisos e do art. 22 do Regulamento do ZEE (anexo do 4.996), não de lei
a = 'decreto-estadual-5793-2016'
s = ler(a)
s = fm_del(s, 'revoga', 'lei-estadual-8935-1989')
s = re.sub(r'^- Revoga, segundo o próprio texto: .*\n', '', s, flags=re.M)
s = nota(s, 'Altera o Regulamento do ZEE PR – Litoral, anexo do [[decreto-estadual-4996-2016|Decreto 4.996/2016]]: arts. 6º, 9º a 11, 15, 21, 23, 27 e outros, '
         'com revogação de incisos (arts. 15 e 27) e do art. 22 do Regulamento, e acréscimo dos arts. 35 a 38. Não há revogação da [[lei-estadual-8935-1989|Lei 8.935/1989]], que só é citada no novo inciso I do art. 15. '
         'O texto das alterações aparece nas citações dos arts. 1º e 2º.')
gravar(a, s)
a = 'decreto-estadual-4996-2016'
s = ler(a)
s = nota(s, 'O ementa traz "REPUBLICADO DIOE 9779 - 12/09/2016" no portal. O Regulamento do ZEE (anexo do decreto) não está no portal e não foi transcrito, '
         'por isso as alterações do [[decreto-estadual-5793-2016|Decreto 5.793/2016]] ao Regulamento não foram compiladas aqui.')
gravar(a, s)

# 4475/2005 altera o regulamento do DER (anexo do 2.458/2000)
a = 'decreto-estadual-4475-2005'
s = ler(a)
s = fm_add(s, 'altera', 'decreto-estadual-2458-2000')
s = nota(s, 'No portal os arts. 3º em diante do decreto vêm dentro do mesmo bloco do art. 2º (a nova seção do regulamento), e por isso ficaram na citação do [[#art2_cpt|art. 2º]], '
         'sem os IDs próprios. O texto está completo; conferir a estrutura no Diário Oficial.')
gravar(a, s)
a = 'decreto-estadual-2458-2000'
s = ler(a)
s = fm_add(s, 'alterado_por', 'decreto-estadual-4475-2005')
s = nota(s, 'O [[decreto-estadual-4475-2005|Decreto 4.475/2005]] incluiu unidades no art. 3º do Anexo (Regulamento do DER) e as seções e subseções correspondentes. Não compilado: o Anexo não consta do portal.')
gravar(a, s)

# 6040/2024 alterado pelo 14.477/2026 (fora da base)
a = 'decreto-estadual-6040-2024'
s = ler(a)
s = nota(s, 'Alterado pelo [[decreto-estadual-14477-2026|Decreto 14.477/2026]] (fora da base), segundo o portal; as listas de espécies são os anexos, que o portal não traz no texto.')
gravar(a, s)

# 7117/2013: alínea "K" em maiúscula colada à "j"
a = 'decreto-estadual-7117-2013'
s = ler(a)
s = troca(s, 'Instituto de Pesos e Medidas- IPEM; K) Conselho Regional de Engenharia, Arquitetura e Agronomia – CREA/PR;',
          'Instituto de Pesos e Medidas- IPEM;\n- **Art. 5º, § 1º, alínea "k"** {#art5_par1_alik} Conselho Regional de Engenharia, Arquitetura e Agronomia – CREA/PR;')
s = sem_nota_parser(s)
s = re.sub(r'^- 1 parágrafo\(s\) sem marcador.*\n', '', s, flags=re.M)
s = nota(s, '[[#art5_par1_alij|Art. 5º, § 1º, alínea "j"]]: a alínea seguinte vem com a letra maiúscula ("K)") na mesma linha no portal; separada como alínea "k".')
gravar(a, s)

# SEMA 3/2019: alínea "h" repetida
a = 'resolucao-sema-3-2019'
s = ler(a)
s = troca(s, '- **Art. 6º, caput, alínea "h"** {#art6_cpt_alih-dup2} Referências bibliográficas.',
          '- **Art. 6º, caput, alínea "k"** {#art6_cpt_alik} Referências bibliográficas.')
s = sem_nota_parser(s)
s = nota(s, '[[#art6_cpt|Art. 6º, caput]]: a última alínea ("Referências bibliográficas") vem rotulada "h", repetindo a alínea "h"; pela sequência é a alínea "k" (ID `art6_cpt_alik`).')
gravar(a, s)

# SEMA 4/2019: súmula truncada
a = 'resolucao-sema-4-2019'
s = ler(a)
s = nota(s, 'A súmula vem truncada no portal ("desmembramento, unificação e fusão de propriedade rural com"); mantida como está. Conferir no Diário Oficial nº 10377, de 15/02/2019.')
gravar(a, s)

a = 'decreto-estadual-9886-2014'
s = ler(a)
s = nota(s, 'Grafia do original mantida: "paragráfo". Declara de utilidade pública e interesse social o Eixo Modal de Paranaguá (citado pelo [[decreto-estadual-5793-2016|Decreto 5.793/2016]], art. 37 do Regulamento do ZEE).')
gravar(a, s)

tags({
    'decreto-estadual-4475-2005': 'orgao-gestor, empreendimento-rodoviario',
    'decreto-estadual-4889-2005': 'materia-prima-florestal, construcao-civil, licitacao',
    'decreto-estadual-4996-2016': 'zoneamento, uso-solo',
    'decreto-estadual-5793-2016': 'zoneamento, uso-solo',
    'decreto-estadual-5899-2017': 'empreendimento-rodoviario',
    'decreto-estadual-5980-2017': 'zoneamento, uso-solo, parcelamento-solo',
    'decreto-estadual-6040-2024': 'fauna, especie-ameacada',
    'decreto-estadual-6252-2006': 'licitacao, contrato-administrativo, poder-publico',
    'decreto-estadual-7117-2013': 'produto-perigoso, plano-atendimento-emergencia',
    'decreto-estadual-7969-2013': 'empreendimento-rodoviario, fiscalizacao',
    'decreto-estadual-8680-2013': 'car, imovel-rural, reserva-legal, app',
    'decreto-estadual-9886-2014': 'utilidade-publica, porto, interesse-social',
    'resolucao-cema-98-2016': 'fauna, empreendimento-rodoviario, monitoramento',
    'resolucao-sedest-27-2021': 'especie-exotica, app',
    'resolucao-sedest-38-2021': 'licenciamento-ambiental, certidao, licenca-vencida',
    'resolucao-sema-26-2013': 'estudo-impacto-ambiental, estudo-ambiental',
    'resolucao-sema-28-2014': 'municipio-capacitado, licenciamento-municipal, orgao-ambiental-capacitado',
    'resolucao-sema-3-2019': 'mata-atlantica, supressao-vegetacao, compensacao',
    'resolucao-sema-4-2019': 'desmembramento, imovel-rural, averbacao',
    'resolucao-sema-46-2015': 'licenciamento-ambiental, empreendimento-rodoviario',
    'resolucao-sema-80-2015': 'unidade-conservacao, incentivo, programa-ambiental',
})
consultas({
    'decreto-estadual-4475-2005': ('norma', 'der | departamento de estradas de rodagem', S_),
    'decreto-estadual-4889-2005': ('norma', 'madeira nativa em obras publicas | madeira em obras de engenharia', S_),
    'decreto-estadual-4996-2016': ('norma', 'zoneamento ecologico economico do litoral | zee litoral', S_),
    'decreto-estadual-5793-2016': ('norma', 'zoneamento ecologico economico do litoral | zee litoral', S_),
    'decreto-estadual-5899-2017': ('norma', 'sistema rodoviario estadual | rodovia estadual', S_),
    'decreto-estadual-5980-2017': ('norma', 'pontal do parana | zoneamento do litoral', S_),
    'decreto-estadual-6040-2024': ('norma', 'fauna ameacada de extincao | especies ameacadas', S_),
    'decreto-estadual-6252-2006': ('norma', 'licitacao sustentavel | compras publicas ambientais', S_),
    'decreto-estadual-7117-2013': ('norma', 'emergencia ambiental | produtos quimicos perigosos', S_),
    'decreto-estadual-7969-2013': ('norma', 'taxa de fiscalizacao | faixa de dominio | der', S_),
    'decreto-estadual-8680-2013': ('ambos', 'sicar | cadastro ambiental rural', S_),
    'decreto-estadual-9886-2014': ('norma', 'eixo modal de paranagua | porto de paranagua', S_),
    'resolucao-cema-98-2016': ('norma', 'atropelamento de fauna | fauna silvestre em rodovias', S_),
    'resolucao-sedest-27-2021': ('norma', 'especies exoticas em app | retirada de especie exotica', S_),
    'resolucao-sedest-38-2021': ('dispositivo', '', T_),
    'resolucao-sema-26-2013': ('dispositivo', '', T_),
    'resolucao-sema-28-2014': ('norma', 'municipio capacitado | licenciamento municipal', S_),
    'resolucao-sema-3-2019': ('norma', 'compensacao em supressao de mata atlantica', S_),
    'resolucao-sema-4-2019': ('norma', 'desmembramento de propriedade rural | unificacao de imoveis rurais', S_),
    'resolucao-sema-46-2015': ('norma', 'empreendimento viario | rodovia', S_),
    'resolucao-sema-80-2015': ('norma', 'pagamento por servicos ambientais | rppn', S_),
}, {
    'decreto-estadual-4475-2005': ['departamento de estradas de rodagem'],
    'decreto-estadual-4889-2005': ['madeira nativa em obras publicas'],
    'decreto-estadual-4996-2016': ['zoneamento ecologico economico do litoral', 'zee litoral'],
    'decreto-estadual-5793-2016': ['zoneamento ecologico economico do litoral', 'zee litoral'],
    'decreto-estadual-5899-2017': ['sistema rodoviario estadual', 'rodovia estadual'],
    'decreto-estadual-5980-2017': ['pontal do parana', 'zoneamento do litoral'],
    'decreto-estadual-6040-2024': ['fauna ameacada de extincao', 'especies ameacadas'],
    'decreto-estadual-6252-2006': ['licitacao sustentavel'],
    'decreto-estadual-7117-2013': ['emergencia ambiental', 'produtos quimicos perigosos'],
    'decreto-estadual-7969-2013': ['faixa de dominio de rodovia', 'taxa de fiscalizacao de faixa de dominio'],
    'decreto-estadual-8680-2013': ['sicar', 'cadastro ambiental rural'],
    'decreto-estadual-9886-2014': ['eixo modal de paranagua', 'porto de paranagua'],
    'resolucao-cema-98-2016': ['atropelamento de fauna'],
    'resolucao-sedest-27-2021': ['especies exoticas em app'],
    'resolucao-sema-28-2014': ['municipio capacitado'],
    'resolucao-sema-3-2019': ['compensacao em supressao de mata atlantica'],
    'resolucao-sema-4-2019': ['desmembramento de propriedade rural'],
    'resolucao-sema-46-2015': ['empreendimento viario'],
    'resolucao-sema-80-2015': ['pagamento por servicos ambientais', 'rppn'],
})
