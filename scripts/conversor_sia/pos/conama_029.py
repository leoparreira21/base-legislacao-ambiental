# Lote conama-029: CONAMA 472/2015 (dispersantes químicos em incidentes de poluição por óleo no mar).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-472-2015': S_('Uso de dispersantes químicos em incidentes de poluição por óleo no mar: hipóteses, proibições e áreas de restrição, comunicação ao IBAMA, monitoramento, relatórios e árvore de decisão'),
}
AMB = {
    'resolucao-conama-472-2015': ['poluicao por oleo', 'derramamento de oleo', 'dispersante quimico', 'incidente de poluicao por oleo no mar', 'zona costeira'],
}
consultas(USO, AMB)
