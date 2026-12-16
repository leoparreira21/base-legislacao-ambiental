# Consultas do lote gov-004 (concessão florestal federal: Resolução SFB 16/2012, do PDF de página do DOU hospedado no gov.br/florestal).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-sfb-16-2012': S_('garantia dos contratos de concessão florestal federais'),
}
AMB = {
    'resolucao-sfb-16-2012': ['concessao florestal', 'garantia de contrato de concessao florestal', 'valor de referencia do contrato', 'unidade de manejo florestal', 'florestas publicas federais'],
}
consultas(USO, AMB)
