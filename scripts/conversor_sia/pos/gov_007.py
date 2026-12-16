# Consultas do lote gov-007 (Cadastro Ambiental Rural: IN MMA 2/2014 e 3/2014, dos PDFs institucionais do SICAR).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'instrucao-normativa-mma-2-2014': S_('Cadastro Ambiental Rural (CAR) e Sistema de Cadastro Ambiental Rural (SICAR)'),
    'instrucao-normativa-mma-3-2014': S_('política de integração e segurança da informação do SICAR'),
}
AMB = {
    'instrucao-normativa-mma-2-2014': ['cadastro ambiental rural', 'car', 'sicar', 'inscricao no car', 'demonstrativo da situacao do car', 'imovel rural', 'reserva legal do imovel rural'],
    'instrucao-normativa-mma-3-2014': ['sicar', 'cadastro ambiental rural', 'seguranca da informacao do sicar', 'politica de integracao e seguranca da informacao', 'informacoes sigilosas do sicar'],
}
consultas(USO, AMB)
