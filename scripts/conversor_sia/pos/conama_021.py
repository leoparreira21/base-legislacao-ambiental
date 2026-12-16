# Lote conama-021: CONAMA 415/2009 (PROCONVE L6, veículos leves; revoga o art. 23 da 315/2002 a partir de 1/1/2013).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-415-2009': S_('PROCONVE fase L6: limites de emissão de escapamento e evaporativa de veículos leves novos, combustíveis de referência, procedimentos de ensaio, autodiagnose (OBD) de leves Diesel; revoga o art. 23 da Resolução 315/2002'),
}
AMB = {
    'resolucao-conama-415-2009': ['poluicao veicular', 'proconve', 'veiculo automotor', 'veiculo leve', 'motor diesel', 'emissao veicular', 'autodiagnose', 'combustivel de referencia'],
}
consultas(USO, AMB)
