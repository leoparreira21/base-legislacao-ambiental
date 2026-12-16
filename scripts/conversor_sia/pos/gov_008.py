# Consultas do lote gov-008 (Câmara dos Deputados, texto atualizado: Lei 6.902/1981, Estações Ecológicas e Áreas de Proteção Ambiental).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'lei-federal-6902-1981': S_('Estações Ecológicas e Áreas de Proteção Ambiental (unidades de conservação)'),
}
AMB = {
    'lei-federal-6902-1981': ['estacao ecologica', 'area de protecao ambiental', 'apa', 'unidade de conservacao', 'zoneamento de area de protecao ambiental'],
}
consultas(USO, AMB)
