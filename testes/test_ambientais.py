"""Classificação de norma ambiental (consultas/normas-ambientais.json): vale o assunto da norma,
não o das leis que ela cita ou altera de passagem."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from gerar_html import leis_decretos_ambientais  # noqa: E402


def lei(ementa, altera='', tipo='lei'):
    return {'tipo': tipo, 'norma': 'Lei Federal nº 1/2030', 'ementa': ementa, 'altera': altera}


class Ambientais(unittest.TestCase):
    def test_assunto_da_norma(self):
        fms = {
            'x-pnma': lei('Dispõe sobre a Política Nacional do Meio Ambiente.'),
            'x-altera-pnma': lei('Altera a Lei nº 1, de 2030.', '["[[x-pnma]]"]'),
            'x-transporte': lei('Institui o transporte coletivo; e altera a Lei nº 1 (Política Nacional do Meio Ambiente).', '["[[x-pnma]]"]'),
            'x-ministerios': lei('Dispõe sobre a organização dos Ministérios.', '["[[x-pnma]]"]'),
        }
        amb = leis_decretos_ambientais(fms)
        self.assertEqual({a for a in fms if a in amb}, {'x-pnma', 'x-altera-pnma'})


if __name__ == '__main__':
    unittest.main()
