"""Regressões da formatação do número de um ato no título."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from numeracao_titulos import formatar_titulo


class TestNumeracaoTitulos(unittest.TestCase):
    def test_milhar_e_ano(self):
        for original, esperado in (
            ('Lei Estadual nº 21023/2022', 'Lei Estadual nº 21.023/2022'),
            ('Decreto Estadual nº 9541, de 10 de abril de 2025', 'Decreto Estadual nº 9.541, de 10 de abril de 2025'),
            ('"Medida Provisória nº 2180-35/2001"', '"Medida Provisória nº 2.180-35/2001"'),
            ('Portaria nº 1/2026', 'Portaria nº 1/2026'),
            ('Lei nº 1000000/2.026', 'Lei nº 1.000.000/2026'),
            ('Constituição Federal de 1988', 'Constituição Federal de 1988'),
            ('Resolução CONAMA nº 1A/1986', 'Resolução CONAMA nº 1A/1986'),
        ):
            with self.subTest(original=original):
                self.assertEqual(formatar_titulo(original), esperado)
                self.assertEqual(formatar_titulo(esperado), esperado)
