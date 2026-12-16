# Consultas do lote gov-001 (atos federais do IBAMA e outros do gov.br; Planalto e DOU fora de alcance nesta sessão).
# O texto das normas foi montado a partir de PDFs do gov.br/ibama (ver "Notas de transcrição" de cada uma).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'instrucao-normativa-ibama-1-2017': S_('controle de origem de produto florestal (DOF)'),
    'instrucao-normativa-ibama-146-2007': S_('manejo de fauna silvestre em empreendimentos'),
    'instrucao-normativa-ibama-21-2014': S_('controle de origem de produto florestal (Sinaflor e DOF)'),
}
AMB = {
    'instrucao-normativa-ibama-21-2014': ['sinaflor', 'documento de origem florestal', 'dof', 'controle de origem de produto florestal', 'coeficiente de rendimento volumetrico', 'glossario de produto florestal', 'transporte de produto florestal', 'patio de produto florestal'],
    'instrucao-normativa-ibama-1-2017': ['documento de origem florestal', 'dof', 'bloqueio de usuario do dof', 'suspensao de acesso ao dof', 'controle de origem de produto florestal'],
    'instrucao-normativa-ibama-146-2007': ['manejo de fauna silvestre', 'resgate de fauna', 'monitoramento de fauna', 'levantamento de fauna', 'afugentamento de fauna', 'fauna em empreendimento'],
}
consultas(USO, AMB)
