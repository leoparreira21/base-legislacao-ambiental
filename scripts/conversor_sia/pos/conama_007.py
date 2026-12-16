# Lote conama-007: CONAMA 499/2020 (licenciamento do coprocessamento de resíduos em fornos de clínquer; revoga a 264/1999).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-499-2020': S_('Licenciamento do coprocessamento de resíduos em fornos rotativos de produção de clínquer'),
}
AMB = {
    'resolucao-conama-499-2020': ['coprocessamento', 'forno de clinquer', 'forno de cimento', 'cimenteira', 'combustivel alternativo', 'teste de queima', 'estudo de viabilidade de queima', 'teste em branco'],
}
consultas(USO, AMB)
