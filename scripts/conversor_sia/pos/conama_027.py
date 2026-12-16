# Lote conama-027: CONAMA 433/2011 (PROCONVE MAR-I: máquinas agrícolas e rodoviárias).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-433-2011': S_('PROCONVE MAR-I: limites de emissão de poluentes dos motores diesel e de ruído de máquinas agrícolas e rodoviárias novas, com a lista de códigos NCM abrangidos'),
}
AMB = {
    'resolucao-conama-433-2011': ['poluicao veicular', 'proconve', 'maquina agricola', 'maquina rodoviaria', 'emissao veicular', 'ruido'],
}
consultas(USO, AMB)
