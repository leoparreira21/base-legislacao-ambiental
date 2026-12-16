# Lote conama-028: CONAMA 398/2008 (Plano de Emergência Individual para incidentes de poluição por óleo).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-398-2008': S_('Plano de Emergência Individual (PEI) para incidentes de poluição por óleo em águas sob jurisdição nacional: conteúdo mínimo, informações referenciais, dimensionamento da capacidade mínima de resposta (barreiras, recolhedores, CEDRO) e PEI simplificado'),
}
AMB = {
    'resolucao-conama-398-2008': ['poluicao por oleo', 'derramamento de oleo', 'plano de emergencia individual', 'porto', 'terminal', 'duto', 'plataforma', 'refinaria', 'estaleiro', 'marina'],
}
consultas(USO, AMB)
