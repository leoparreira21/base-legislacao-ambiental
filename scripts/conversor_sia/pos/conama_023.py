# Lote conama-023: CONAMA 454/2012 (gerenciamento do material a ser dragado; revoga a 344/2004 e a 421/2010).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-454-2012': S_('dragagem e disposição do material dragado em solo ou em águas sob jurisdição nacional: plano de amostragem, caracterização física, química e ecotoxicológica, valores orientadores (Tabela III) e uso benéfico; revoga as Resoluções 344/2004 e 421/2010'),
}
AMB = {
    'resolucao-conama-454-2012': ['dragagem', 'material dragado', 'sedimento', 'disposicao de material dragado', 'porto', 'canal hidroviario'],
}
consultas(USO, AMB)
