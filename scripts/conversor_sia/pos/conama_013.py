# Lote conama-013: CONAMA 418/2009 (inspeção veicular; compilada com a 426/2010 e a 435/2011) e 435/2011.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-418-2009': S_('Planos de Controle de Poluição Veicular e programas de inspeção e manutenção de veículos em uso: limites de emissão e ruído (CO, HC, opacidade) para inspeção veicular'),
    'resolucao-conama-435-2011': S_('Altera a Resolução CONAMA 418/2009 (inspeção de motociclos e antecedência da inspeção para o licenciamento anual)'),
}
AMB = {
    'resolucao-conama-418-2009': ['inspecao veicular', 'poluicao veicular', 'veiculo automotor', 'motociclo', 'plano de controle de poluicao veicular', 'pcpv', 'opacidade', 'ruido de veiculo', 'emissao veicular'],
    'resolucao-conama-435-2011': ['inspecao veicular', 'motociclo', 'poluicao veicular', 'veiculo automotor'],
}
consultas(USO, AMB)
