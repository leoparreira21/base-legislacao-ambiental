# Lote conama-030: CONAMA 482/2017 (queima controlada emergencial em incidentes de poluição por óleo no mar).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-482-2017': S_('Queima controlada emergencial em incidentes de poluição por óleo no mar: hipóteses de uso, áreas com restrição e proibidas, comunicação e autorização prévia do IBAMA, estudo de dispersão atmosférica, monitoramento, relatório final e árvore de decisão'),
}
AMB = {
    'resolucao-conama-482-2017': ['poluicao por oleo', 'derramamento de oleo', 'queima controlada', 'incidente de poluicao por oleo no mar', 'zona costeira'],
}
consultas(USO, AMB)
