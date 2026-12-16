# Lote conama-020: CONAMA 451/2012 (altera a Tabela 3 do Anexo I da 418/2009) e 456/2013 (corrige a Tabela I do Anexo da 432/2011).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-451-2012': S_('Inspeção veicular: novos limites de CO e HC em marcha lenta de motociclos de 4 tempos (Tabela 3 da Resolução 418/2009) e limites para homologação'),
    'resolucao-conama-456-2013': S_('PROMOT fase M4: correção da Tabela I (limites de CO, HC e NOx de motociclos e similares) da Resolução 432/2011'),
}
AMB = {
    'resolucao-conama-451-2012': ['poluicao veicular', 'inspecao veicular', 'motociclo', 'veiculo automotor', 'emissao veicular'],
    'resolucao-conama-456-2013': ['poluicao veicular', 'promot', 'motociclo', 'veiculo automotor', 'emissao veicular'],
}
consultas(USO, AMB)
