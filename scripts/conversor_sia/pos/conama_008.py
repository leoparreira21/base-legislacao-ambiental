# Lote conama-008: CONAMA 10/1990 (extração mineral classe II), 10/1996 (praias de desova de tartarugas) e 23/1994 (petróleo e gás natural).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-10-1990': S_('Licenciamento ambiental da extração mineral da classe II'),
    'resolucao-conama-10-1996': S_('Licenciamento ambiental em praias de desova de tartarugas marinhas'),
    'resolucao-conama-23-1994': S_('Licenciamento da exploração e lavra de petróleo e gás natural (EXPROPER)'),
}
AMB = {
    'resolucao-conama-10-1990': ['mineracao', 'extracao mineral', 'lavra', 'classe ii', 'registro de licenciamento', 'dnpm'],
    'resolucao-conama-10-1996': ['tartaruga marinha', 'desova', 'praia', 'projeto tamar', 'licenciamento em praia'],
    'resolucao-conama-23-1994': ['petroleo', 'gas natural', 'exploracao de petroleo', 'perfuracao de pocos', 'exproper', 'lpper', 'lppro'],
}
consultas(USO, AMB)
