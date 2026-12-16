# Consultas do lote gov-009 (Câmara dos Deputados: Lei 7.804/1989, que altera a Lei 6.938/1981 e outras).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

T_ = lambda m: ('norma', 'padrão: fora de ambitos.json (transversal)', m)
USO = {
    'lei-federal-7804-1989': T_('Altera a Política Nacional do Meio Ambiente (Lei 6.938/1981) e outras leis: matéria transversal'),
}
AMB = {}
consultas(USO, AMB)
