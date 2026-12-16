# Lote conama-012: CONAMA 491/2018 (padrões de qualidade do ar), compilada com as Resoluções 506/2024 e 513/2026.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-491-2018': S_('Qualidade do ar ambiente: plano para episódios críticos de poluição do ar (arts. 10 e 11), níveis de atenção, alerta e emergência (Anexo III) e IQAR (Anexo IV); padrões e demais artigos revogados pelas Resoluções 506/2024 e 513/2026'),
}
AMB = {
    'resolucao-conama-491-2018': ['qualidade do ar', 'padrao de qualidade do ar', 'episodio critico', 'poluicao do ar', 'iqar', 'indice de qualidade do ar', 'material particulado', 'nivel de atencao', 'nivel de alerta', 'nivel de emergencia'],
}
consultas(USO, AMB)
