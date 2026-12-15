# Edições manuais do lote pr-005 (Decreto 5.040/1989, revogado, citado pela base).
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import *  # noqa: E402,F401,F403

a = 'decreto-estadual-5040-1989'
s = ler(a)
s = nota(s, 'Revogado pelo [[decreto-estadual-5980-2017|Decreto 5.980/2017]] (anotação do portal e relação já registrada na base). O texto é o da redação publicada, mantido como histórico porque quatro normas da base o citam.')
s = nota(s, 'O [[#art4|art. 4º]] altera o Regulamento do Decreto nº 2.722, de 14/03/1984 (arts. 2º, incisos IV, V e VIII, e 6º, com a revogação do inciso VI e o acréscimo do inciso IX). O Decreto 2.722/1984 ainda não está na base, então a alteração não foi compilada. '
         'As reticências pontilhadas dentro das citações são do original.')
s = nota(s, 'O Regulamento de macrozoneamento do litoral, anexo do decreto, não consta do portal e não foi transcrito.')
gravar(a, s)
tags({'decreto-estadual-5040-1989': 'zoneamento, uso-solo, unidade-conservacao'})
consultas({'decreto-estadual-5040-1989': ('norma', 'macrozoneamento do litoral | zoneamento do litoral paranaense', S_)},
          {'decreto-estadual-5040-1989': ['macrozoneamento do litoral', 'zoneamento do litoral paranaense']})
