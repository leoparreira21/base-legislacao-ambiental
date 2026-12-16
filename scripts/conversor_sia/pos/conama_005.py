# Lote conama-005: Resolução CONAMA 452/2012 (importação de resíduos) e revogação das Resoluções 8/1991 e 244/1998.
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

S_ = lambda m: ('norma', 'setorial em ambitos.json', m)
USO = {
    'resolucao-conama-452-2012': S_('Controle da importação de resíduos (Convenção da Basileia)'),
}
AMB = {
    'resolucao-conama-452-2012': ['importacao de residuos', 'convencao da basileia', 'residuo perigoso', 'movimento transfronteirico de residuos', 'pneu usado'],
}
consultas(USO, AMB)

# Revogação expressa (art. 15 da 452/2012) nas duas resoluções que já estavam na base.
NOVA = 'resolucao-conama-452-2012'
for arq in ('resolucao-conama-8-1991', 'resolucao-conama-244-1998'):
    p = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'normas', arq + '.md')
    s = open(p, encoding='utf-8').read()
    s = s.replace('situacao: vigente', 'situacao: revogada', 1)
    s = re.sub(r'^revogado_por: \[\]', f'revogado_por: ["[[{NOVA}]]"]', s, count=1, flags=re.M)
    s = re.sub(r'^(cita: \[.*?)\]$', lambda m: m.group(1) + f', "[[{NOVA}]]"]', s, count=1, flags=re.M)
    marca = 'Observações do conversor (não são texto normativo):\n'
    add = f'- **Revogação expressa.** Revogada pelo art. 15 da [[{NOVA}|Resolução CONAMA nº 452/2012]] (controle da importação de resíduos).\n'
    assert marca in s
    s = s.replace(marca, marca + '\n' + add, 1) if add not in s else s
    open(p, 'w', encoding='utf-8').write(s)
