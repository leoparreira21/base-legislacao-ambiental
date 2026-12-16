# Consultas do lote conama-002 (resoluções CONAMA do portal que não estão na faixa do Codex).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-484-2018': S_('coeficiente de rendimento volumetrico de produto florestal'),
}
AMB = {
    'resolucao-conama-484-2018': ['coeficiente de rendimento volumetrico', 'crv', 'inspecao de industria madeireira', 'estudo de crv por grupo de especies'],
}
consultas(USO, AMB)
