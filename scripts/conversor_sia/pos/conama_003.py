# Consultas do lote conama-003 (resoluções CONAMA alteradoras do portal: 448/2012 e 469/2015 -> 307/2002; 397/2008 -> 357/2005).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-448-2012': S_('Altera a Resolução CONAMA 307/2002 (resíduos da construção civil)'),
    'resolucao-conama-469-2015': S_('Altera a Resolução CONAMA 307/2002 (resíduos da construção civil)'),
    'resolucao-conama-397-2008': S_('Altera padrões de lançamento de efluentes da Resolução CONAMA 357/2005 (art. 34, hoje revogado)'),
}
AMB = {
    'resolucao-conama-448-2012': ['residuo da construcao civil', 'plano municipal de gestao de residuos da construcao civil', 'area de transbordo e triagem'],
    'resolucao-conama-469-2015': ['residuo da construcao civil', 'embalagem de tinta imobiliaria', 'logistica reversa de embalagem de tinta'],
    'resolucao-conama-397-2008': ['padrao de lancamento de efluentes', 'lancamento de efluentes'],
}
consultas(USO, AMB)
