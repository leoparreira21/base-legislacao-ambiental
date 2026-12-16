# Lote conama-024: CONAMA 493/2019 (PROMOT fase M5; altera a 432/2011 e revoga os arts. 10 e 11 da 297/2002).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-493-2019': S_('PROMOT fase M5: limites de emissão de escapamento, evaporativa e de ruído de ciclomotores, motociclos, triciclos e quadriciclos novos, durabilidade (fatores de deterioração), OBD M1/M2 e RVEP; altera a Resolução 432/2011'),
}
AMB = {
    'resolucao-conama-493-2019': ['poluicao veicular', 'promot', 'motociclo', 'ciclomotor', 'veiculo automotor', 'emissao veicular', 'autodiagnose', 'ruido veicular'],
}
consultas(USO, AMB)
