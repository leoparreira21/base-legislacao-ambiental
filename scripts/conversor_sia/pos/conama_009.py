# Lote conama-009: CONAMA 312/2002 (licenciamento da carcinicultura na zona costeira; anexos II e III tipo 2).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-312-2002': S_('Licenciamento ambiental da carcinicultura (cultivo de camarão) na zona costeira'),
}
AMB = {
    'resolucao-conama-312-2002': ['carcinicultura', 'cultivo de camarao', 'viveiro de camarao', 'manguezal', 'zona costeira', 'despesca', 'pos-larva'],
}
consultas(USO, AMB)
