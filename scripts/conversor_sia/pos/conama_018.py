# Lote conama-018: CONAMA 305/2002 (licenciamento ambiental, EIA/RIMA com OGM e derivados).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-305-2002': S_('Licenciamento ambiental, EIA/RIMA e registro de pesquisa com organismos geneticamente modificados (OGM) e derivados: pesquisa confinada, pesquisa em campo (LOAP), liberação comercial e áreas com restrição'),
}
AMB = {
    'resolucao-conama-305-2002': ['organismo geneticamente modificado', 'ogm', 'transgenico', 'biosseguranca', 'liberacao comercial de ogm', 'pesquisa com ogm', 'ctnbio'],
}
consultas(USO, AMB)
