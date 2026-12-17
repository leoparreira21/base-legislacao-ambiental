# Lote conama-036: CONAMA 436/2011 (limites de emissão atmosférica para fontes fixas anteriores a 2/1/2007).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-436-2011': S_('Limites de emissão de poluentes atmosféricos para fontes fixas instaladas antes de 2/1/2007: caldeiras (óleo, gás, biomassa), turbinas a gás, refinarias, celulose, chumbo, alumínio, vidro, cimento, fertilizantes e siderurgia; monitoramento'),
}
AMB = {
    'resolucao-conama-436-2011': ['emissao atmosferica de fonte fixa', 'limite de emissao de poluentes atmosfericos', 'caldeira', 'turbina a gas', 'refinaria de petroleo', 'fabricacao de celulose', 'fusao secundaria de chumbo', 'aluminio primario', 'forno de fusao de vidro', 'cimento portland', 'fabricacao de fertilizantes', 'siderurgia', 'pelotizacao'],
}
consultas(USO, AMB)
