# Lote conama-006: CONAMA 460/2013 (altera a 420/2009), 497/2020 (altera a 411/2009) e 9/1990 (licenciamento de extração mineral).
# As compilações na 420/2009 e na 411/2009 (e a remissão do Anexo VII nos anexos 4 e 6 da 411) foram feitas à mão no lote;
# aqui ficam só as consultas.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-460-2013': S_('Altera prazo e acrescenta parágrafo na CONAMA 420/2009 (valores de referência de qualidade do solo)'),
    'resolucao-conama-497-2020': S_('Altera a CONAMA 411/2009 (inspeção de indústrias de produtos florestais madeireiros)'),
    'resolucao-conama-9-1990': S_('Licenciamento ambiental de extração mineral (pesquisa, lavra e beneficiamento)'),
}
AMB = {
    'resolucao-conama-460-2013': ['valor de referencia de qualidade do solo', 'vrq', 'area contaminada', 'solo contaminado'],
    'resolucao-conama-497-2020': ['coeficiente de rendimento volumetrico', 'crv', 'inspecao de industria madeireira', 'glossario de produto de madeira', 'madeira beneficiada', 'documento de transporte'],
    'resolucao-conama-9-1990': ['mineracao', 'extracao mineral', 'lavra', 'pesquisa mineral', 'portaria de lavra', 'guia de utilizacao'],
}
consultas(USO, AMB)
# a ementa da 411 mudou com a 497/2020 (o CSV tem BOM: manter)
p = os.path.join(B, 'uso-normas.csv')
bruto = open(p, encoding='utf-8', newline='').read()
ls = bruto.split('\n')
for i, l in enumerate(ls):
    if l.startswith('resolucao-conama-411-2009;'):
        ls[i] = l.replace('produtos e subprodutos florestais madeireiros de origem nativa', 'produtos florestais madeireiros brutos e processados de origem nativa', 1)
open(p, 'w', encoding='utf-8', newline='').write('\n'.join(ls))
