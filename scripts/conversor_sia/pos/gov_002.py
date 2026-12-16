# Consultas do lote gov-002 (INs do IBAMA sobre compensação ambiental, de PDFs de páginas do DOU hospedadas no gov.br/ibama).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'instrucao-normativa-ibama-8-2011': S_('compensação ambiental do licenciamento federal (cálculo e destinação a unidades de conservação)'),
    'instrucao-normativa-ibama-11-2013': S_('compensação ambiental do licenciamento federal (correção do valor pela Selic)'),
    'portaria-conjunta-mma-ibama-icmbio-225-2011': S_('compensação ambiental federal (Comitê de Compensação Ambiental Federal)'),
}
AMB = {
    'instrucao-normativa-ibama-8-2011': ['compensacao ambiental', 'grau de impacto', 'valor de referencia', 'plano de compensacao ambiental', 'camara federal de compensacao ambiental', 'comite de compensacao ambiental federal', 'compensacao ambiental federal', 'unidade de conservacao beneficiada'],
    'instrucao-normativa-ibama-11-2013': ['compensacao ambiental', 'correcao do valor da compensacao ambiental', 'selic', 'compensacao ambiental federal'],
    'portaria-conjunta-mma-ibama-icmbio-225-2011': ['compensacao ambiental', 'compensacao ambiental federal', 'comite de compensacao ambiental federal', 'ccaf', 'camara federal de compensacao ambiental'],
}
consultas(USO, AMB)
