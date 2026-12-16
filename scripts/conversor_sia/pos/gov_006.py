# Consultas do lote gov-006 (licenciamento federal e órgãos intervenientes: Portaria Interministerial 60/2015, do PDF do gov.br/iphan).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

USO = {
    'portaria-interministerial-60-2015': ('norma', T_, 'procedimentos de FUNAI, FCP, IPHAN e Ministério da Saúde no licenciamento ambiental federal do Ibama'),
}
AMB = {}
consultas(USO, AMB)
