# Consultas do lote gov-010 (Câmara dos Deputados, publicação original: Decretos 1.775/1996, 94.076/1987 e 76.470/1975).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'decreto-federal-1775-1996': S_('Demarcação administrativa de terras indígenas'),
    'decreto-federal-94076-1987': S_('Programa Nacional de Microbacias Hidrográficas'),
    'decreto-federal-76470-1975': S_('Programa Nacional de Conservação dos Solos (extinto pelo Decreto 94.076/1987)'),
}
AMB = {
    'decreto-federal-1775-1996': ['terra indigena', 'demarcacao de terra indigena', 'funai'],
    'decreto-federal-94076-1987': ['microbacia hidrografica', 'conservacao do solo', 'manejo de recursos naturais renovaveis'],
    'decreto-federal-76470-1975': ['conservacao do solo', 'programa nacional de conservacao dos solos'],
}
consultas(USO, AMB)
