# Lote conama-015: PROCONVE, resoluções CONAMA 14, 15, 16 e 17/1995 (15 compilada com a 242/1998; 14 compilada com a 315/2002).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-14-1995': S_('PROCONVE: programa trienal de ensaios de durabilidade e fatores de deterioração das emissões de veículos leves do ciclo Otto (fabricantes e importadores)'),
    'resolucao-conama-15-1995': S_('PROCONVE: classificação de veículos leves e pesados e limites de emissão de gases, material particulado e evaporativa de veículos novos (ciclos Otto e Diesel)'),
    'resolucao-conama-16-1995': S_('PROCONVE: homologação e certificação de motores Diesel de veículos novos quanto ao índice de fumaça (opacidade) em aceleração livre e etiqueta de opacidade'),
    'resolucao-conama-17-1995': S_('Limites máximos de ruído de veículos de passageiros modificados ou encarroçados (encarroçadores, chassi e plataforma rodante de ônibus)'),
}
AMB = {
    'resolucao-conama-14-1995': ['poluicao veicular', 'proconve', 'veiculo automotor', 'veiculo leve', 'emissao veicular', 'fator de deterioracao'],
    'resolucao-conama-15-1995': ['poluicao veicular', 'proconve', 'veiculo automotor', 'veiculo leve', 'emissao veicular', 'material particulado de veiculo'],
    'resolucao-conama-16-1995': ['poluicao veicular', 'proconve', 'veiculo automotor', 'motor diesel', 'opacidade', 'fumaca preta', 'emissao veicular'],
    'resolucao-conama-17-1995': ['ruido de veiculo', 'poluicao sonora de veiculo', 'veiculo automotor', 'encarrocamento', 'proconve'],
}
consultas(USO, AMB)
