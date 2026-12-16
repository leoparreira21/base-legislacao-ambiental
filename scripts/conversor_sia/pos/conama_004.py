# Consultas do lote conama-004 (resoluções CONAMA 6/1987, 7/1987 e 8/1990, do portal).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-6-1987': S_('Licenciamento ambiental de obras do setor de geração de energia elétrica'),
    'resolucao-conama-7-1987': S_('Uso de amianto (asbestos): advertência em produtos'),
    'resolucao-conama-8-1990': S_('Limites de emissão de poluentes do ar para combustão externa em fontes fixas'),
}
AMB = {
    'resolucao-conama-6-1987': ['usina hidreletrica', 'usina termeletrica', 'linha de transmissao', 'subestacao', 'setor eletrico', 'geracao de energia eletrica', 'licenciamento de empreendimento eletrico'],
    'resolucao-conama-7-1987': ['amianto', 'asbesto', 'produto que contem amianto'],
    'resolucao-conama-8-1990': ['combustao externa', 'fonte fixa de poluicao do ar', 'caldeira', 'limite de emissao atmosferica', 'incinerador', 'padrao de emissao de poluentes do ar'],
}
consultas(USO, AMB)
