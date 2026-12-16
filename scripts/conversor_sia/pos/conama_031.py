# Lote conama-031: CONAMA 467/2015 (autorização de uso de produtos e agentes de processos para controle de organismos em corpos hídricos).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-467-2015': S_('Autorização do órgão ambiental para usar produtos e agentes de processos físicos, químicos ou biológicos no controle de organismos ou contaminantes em corpos hídricos superficiais: projeto específico, plano de aplicação, monitoramento, comunicação, responsável técnico e relatório'),
}
AMB = {
    'resolucao-conama-467-2015': ['controle de organismos', 'corpo hidrico', 'cianobacteria', 'recursos hidricos', 'produto quimico em corpo hidrico'],
}
consultas(USO, AMB)
