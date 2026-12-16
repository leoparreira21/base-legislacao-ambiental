# Lote conama-034: CONAMA 422/2010 (educação ambiental) e 425/2010 (agricultura familiar, APP e interesse social).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

TT_ = lambda m: ('norma', T_, m)
USO = {
    'resolucao-conama-422-2010': TT_('Diretrizes para campanhas, ações e projetos de educação ambiental (Lei 9.795/1999 e Decreto 4.281/2002)'),
    'resolucao-conama-425-2010': TT_('Critérios para caracterizar atividades agropecuárias sustentáveis da agricultura familiar como de interesse social, para intervenção em APP'),
}
AMB = {}
consultas(USO, AMB)
