# Lote conama-026: CONAMA 490/2018 (PROCONVE fase P8, veículos pesados).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-490-2018': S_('PROCONVE fase P8: limites de emissão de escapamento, tráfego real, ISC, durabilidade, OBD, ruído e opacidade de veículos pesados novos de uso rodoviário'),
}
AMB = {
    'resolucao-conama-490-2018': ['poluicao veicular', 'proconve', 'veiculo pesado', 'veiculo automotor', 'emissao veicular', 'autodiagnose', 'ruido veicular'],
}
consultas(USO, AMB)
