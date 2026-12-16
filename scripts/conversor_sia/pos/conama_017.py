# Lote conama-017: CONAMA 393/2007 (descarte contínuo de água produzida em plataformas marítimas).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-393-2007': S_('Descarte contínuo de água de processo ou de produção (água produzida) em plataformas marítimas de petróleo e gás natural: padrão de óleos e graxas, monitoramento semestral, vedações e relatório anual'),
}
AMB = {
    'resolucao-conama-393-2007': ['petroleo e gas', 'plataforma maritima', 'agua produzida', 'efluente de plataforma', 'descarte no mar', 'poluicao marinha'],
}
consultas(USO, AMB)
