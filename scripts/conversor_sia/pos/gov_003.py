# Consultas do lote gov-003 (licenciamento federal: Portaria MMA 422/2011, IN Ibama 6/2009 e IN Ibama 5/2012, de PDFs de páginas do DOU hospedadas no gov.br/ibama).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'portaria-mma-422-2011': S_('licenciamento federal de exploração e produção de petróleo e gás natural no mar'),
    'instrucao-normativa-ibama-6-2009': S_('autorização de supressão de vegetação e de utilização de matéria-prima florestal em empreendimentos licenciados pelo Ibama'),
    'instrucao-normativa-ibama-5-2012': S_('transporte interestadual de produtos perigosos (autorização ambiental)'),
}
AMB = {
    'portaria-mma-422-2011': ['exploracao e producao de petroleo e gas natural', 'petroleo e gas natural no ambiente marinho', 'pesquisa sismica', 'perfuracao de pocos marinhos', 'teste de longa duracao', 'avaliacao ambiental de area sedimentar', 'estudo ambiental de sismica', 'estudo ambiental de perfuracao'],
    'instrucao-normativa-ibama-6-2009': ['autorizacao de supressao de vegetacao', 'asv', 'aumpf', 'autorizacao de utilizacao de materia-prima florestal', 'romaneio de materia-prima florestal', 'caracterizacao qualitativa da vegetacao', 'programa de salvamento de germoplasma vegetal'],
    'instrucao-normativa-ibama-5-2012': ['transporte de produtos perigosos', 'autorizacao ambiental de transporte interestadual de produtos perigosos', 'sistema nacional de transporte de produtos perigosos', 'produtos perigosos'],
}
consultas(USO, AMB)
