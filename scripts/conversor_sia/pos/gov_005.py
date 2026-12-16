# Consultas do lote gov-005 (patrimônio arqueológico: Portaria IPHAN 271/2025, do PDF do gov.br/iphan).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'portaria-iphan-271-2025': S_('guarda e cadastro de instituições de guarda e pesquisa de bens arqueológicos'),
}
AMB = {
    'portaria-iphan-271-2025': ['bem arqueologico', 'instituicao de guarda e pesquisa de bens arqueologicos', 'declaracao de endosso institucional', 'cadastro nacional de instituicoes de guarda e pesquisa', 'patrimonio arqueologico'],
}
consultas(USO, AMB)
