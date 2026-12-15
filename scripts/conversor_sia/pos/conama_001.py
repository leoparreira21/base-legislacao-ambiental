# Consultas do lote conama-001 (resoluções CONAMA do portal; Planalto fora de alcance nesta sessão).
# O texto das normas foi montado a partir de PDFs do portal do CONAMA (ver "Notas de transcrição" de cada uma).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

T = ('norma', '', 'padrão: fora de ambitos.json (transversal)')
S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-10-1993': S_('estagios sucessionais da mata atlantica'),
    'resolucao-conama-2-1994': S_('estagios sucessionais da mata atlantica no parana'),
    'resolucao-conama-5-1993': S_('residuos de portos, aeroportos, terminais e servicos de saude'),
    'resolucao-conama-306-2002': S_('auditoria ambiental de instalacoes de petroleo'),
    'resolucao-conama-417-2009': S_('vegetacao de restinga'),
    'resolucao-conama-428-2010': T,
    'resolucao-conama-429-2011': T,
    'resolucao-conama-432-2011': S_('motociclos e veiculos similares'),
    'resolucao-conama-447-2011': S_('especies indicadoras de restinga no parana'),
    'resolucao-conama-470-2015': S_('licenciamento de aeroporto regional'),
    'resolucao-conama-474-2016': S_('coeficiente de rendimento volumetrico de produto florestal'),
}
AMB = {
    'resolucao-conama-10-1993': ['estagio sucessional da mata atlantica', 'vegetacao secundaria da mata atlantica', 'parametros basicos de estagio de regeneracao'],
    'resolucao-conama-2-1994': ['estagio sucessional da mata atlantica no parana', 'especie indicadora da vegetacao secundaria', 'vegetacao secundaria do parana'],
    'resolucao-conama-5-1993': ['residuo de porto e aeroporto', 'residuo de terminal ferroviario e rodoviario', 'plano de gerenciamento de residuos de servicos de saude'],
    'resolucao-conama-306-2002': ['auditoria ambiental', 'auditoria de instalacao de petroleo', 'auditoria ambiental de refinaria'],
    'resolucao-conama-417-2009': ['vegetacao de restinga', 'estagio sucessional da restinga', 'restinga da mata atlantica'],
    'resolucao-conama-432-2011': ['emissao de motocicleta', 'promot', 'emissao de ciclomotor', 'limite de emissao de motociclo'],
    'resolucao-conama-447-2011': ['especie indicadora de restinga', 'estagio sucessional da restinga no parana', 'lista de especie da restinga'],
    'resolucao-conama-470-2015': ['aeroporto regional', 'licenciamento de aeroporto', 'rca de aeroporto', 'ampliacao de aeroporto'],
    'resolucao-conama-474-2016': ['coeficiente de rendimento volumetrico', 'crv', 'inspecao de industria madeireira', 'glossario de produto de madeira'],
}
consultas(USO, AMB)
