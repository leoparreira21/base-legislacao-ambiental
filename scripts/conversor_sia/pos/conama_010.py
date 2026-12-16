# Lote conama-010: CONAMA 316/2002 (tratamento térmico de resíduos; compilada com a 386/2006; anexos II a V tipo 2).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-316-2002': S_('Tratamento térmico de resíduos: incineração, crematórios e limites de emissão atmosférica'),
}
AMB = {
    'resolucao-conama-316-2002': ['tratamento termico', 'incineracao', 'incinerador', 'crematorio', 'cremacao', 'teste de queima', 'residuo de servico de saude', 'dioxinas e furanos'],
}
consultas(USO, AMB)
