# Lote conama-011: CONAMA 413/2009 (licenciamento ambiental da aquicultura, compilada com a 459/2013) e 459/2013 (altera a 413).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-413-2009': S_('Licenciamento ambiental da aquicultura (piscicultura, carcinicultura de água doce, ranicultura, malacocultura, algicultura, parques aquícolas)'),
    'resolucao-conama-459-2013': S_('Altera a Resolução CONAMA 413/2009 (licenciamento simplificado de parques aquícolas, espécies exóticas)'),
}
AMB = {
    'resolucao-conama-413-2009': ['aquicultura', 'piscicultura', 'tanque rede', 'parque aquicola', 'ranicultura', 'malacocultura', 'algicultura', 'viveiro escavado', 'especie exotica', 'forma jovem'],
    'resolucao-conama-459-2013': ['aquicultura', 'parque aquicola', 'piscicultura', 'tanque rede', 'especie exotica'],
}
consultas(USO, AMB)
