# Lote conama-032: CONAMA 463/2014 (controle ambiental de produtos destinados à remediação; revoga a 314/2002).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-463-2014': S_('Produtos remediadores (biorremediadores, bioestimuladores, químicos, fitorremediadores e agentes físicos): registro no IBAMA, autorização de uso pelo órgão ambiental, importação, pesquisa, rotulagem e cancelamento do registro'),
}
AMB = {
    'resolucao-conama-463-2014': ['remediador', 'remediacao', 'biorremediacao', 'area contaminada', 'produto remediador'],
}
consultas(USO, AMB)
