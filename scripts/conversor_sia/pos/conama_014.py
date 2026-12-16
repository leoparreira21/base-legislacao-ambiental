# Lote conama-014: CONAMA 462/2014 (licenciamento de empreendimentos eólicos; altera a 279/2001, compilada).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-462-2014': S_('Licenciamento ambiental de empreendimentos de geração de energia elétrica a partir de fonte eólica em superfície terrestre (procedimento simplificado, EIA/RIMA, complexos eólicos, microgeradores)'),
}
AMB = {
    'resolucao-conama-462-2014': ['energia eolica', 'usina eolica', 'parque eolico', 'complexo eolico', 'aerogerador', 'microgerador eolico', 'geracao de energia eletrica'],
}
consultas(USO, AMB)
