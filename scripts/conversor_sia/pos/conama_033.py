# Lote conama-033: CONAMA 480/2017, 486/2018, 488/2018, 407/2009 e 409/2009 (resoluções que revogam ou reconhecem a revogação de outras).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
TT_ = lambda m: ('norma', T_, m)
USO = {
    'resolucao-conama-480-2017': TT_('Reconhece a revogação das Resoluções CONAMA 5/1985 (pentaclorofenol), 14/1986 e 11/1990 (planos de manejo da Mata Atlântica)'),
    'resolucao-conama-486-2018': TT_('Reconhece a revogação das Resoluções CONAMA 4/1995 (áreas de segurança aeroportuária) e 248/1999 (manejo florestal na Mata Atlântica do Sul da Bahia)'),
    'resolucao-conama-488-2018': S_('Reconhece a revogação da Resolução CONAMA 341/2003 (turismo sustentável como interesse social para ocupar dunas na Zona Costeira)'),
    'resolucao-conama-407-2009': TT_('Revoga a Resolução CONAMA 400/2008, que instituía a Câmara Técnica Recursal de Infrações Ambientais'),
    'resolucao-conama-409-2009': TT_('Revoga a Resolução CONAMA 408/2009, expedida por força de ordem judicial liminar depois suspensa'),
}
AMB = {
    'resolucao-conama-488-2018': ['zona costeira', 'duna', 'turismo'],
}
consultas(USO, AMB)
