# Lote conama-022: CONAMA 465/2014 (licenciamento de postos e centrais de recebimento de embalagens de agrotóxicos; revoga a 334/2003).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-465-2014': S_('licenciamento de postos e centrais de recebimento de embalagens de agrotóxicos e afins, vazias ou contendo resíduos: requisitos, critérios técnicos e exigências mínimas de instalações'),
}
AMB = {
    'resolucao-conama-465-2014': ['agrotoxico', 'embalagem de agrotoxico', 'posto de recebimento', 'central de recebimento', 'afins'],
}
consultas(USO, AMB)
