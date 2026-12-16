# Lote conama-019: CONAMA 403/2008 (PROCONVE P-7, veículos pesados novos).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-403-2008': S_('PROCONVE fase P-7: limites de emissão de motores Diesel de veículos pesados novos a partir de 2012, autodiagnose (OBD), óleo Diesel padrão de ensaio e comercial (S10), agente redutor líquido de NOx'),
}
AMB = {
    'resolucao-conama-403-2008': ['poluicao veicular', 'proconve', 'veiculo automotor', 'veiculo pesado', 'motor diesel', 'emissao veicular', 'autodiagnose', 'oleo diesel'],
}
consultas(USO, AMB)
