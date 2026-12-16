# Lote conama-035: CONAMA 297/2002 (limites de emissão para ciclomotores, motociclos e similares; PROMOT).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-297-2002': S_('Limites de emissão de gases poluentes por ciclomotores, motociclos e similares novos; Licença para Uso da Configuração (LCM) e PROMOT'),
}
AMB = {
    'resolucao-conama-297-2002': ['emissao de motocicleta', 'promot', 'emissao de ciclomotor', 'limite de emissao de motociclo'],
}
consultas(USO, AMB)
