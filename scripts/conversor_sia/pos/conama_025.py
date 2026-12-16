# Lote conama-025: CONAMA 492/2018 (PROCONVE fases L7 e L8; acrescenta o art. 1-A à 15/1995).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-492-2018': S_('PROCONVE fases L7 e L8: limites de emissão de escapamento, evaporativa e de abastecimento, amônia, tráfego real, durabilidade, OBD, ruído e opacidade de veículos leves novos; acrescenta o art. 1-A à Resolução 15/1995'),
}
AMB = {
    'resolucao-conama-492-2018': ['poluicao veicular', 'proconve', 'veiculo leve', 'veiculo automotor', 'emissao veicular', 'autodiagnose', 'ruido veicular'],
}
consultas(USO, AMB)
