# Lote conama-016: PROCONVE, CONAMA 315/2002 (novas etapas L-4/L-5/P-5/P-6; altera a 14/1995, compilada) e 414/2009 (CAP; altera a 18/1986).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-315-2002': S_('PROCONVE: limites de emissão de escapamento e evaporativa de veículos leves (fases L-4 e L-5) e de motores Diesel de veículos pesados (P-5 e P-6), fatores de deterioração, autodiagnose (OBD) e combustíveis de ensaio'),
    'resolucao-conama-414-2009': S_('Comissão de Acompanhamento e Avaliação do PROCONVE (CAP): objetivos, composição e funcionamento; altera a Resolução CONAMA 18/1986'),
}
AMB = {
    'resolucao-conama-315-2002': ['poluicao veicular', 'proconve', 'veiculo automotor', 'veiculo leve', 'veiculo pesado', 'motor diesel', 'emissao veicular', 'autodiagnose', 'fator de deterioracao'],
    'resolucao-conama-414-2009': ['poluicao veicular', 'proconve', 'veiculo automotor', 'emissao veicular'],
}
consultas(USO, AMB)
