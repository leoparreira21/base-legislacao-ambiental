import html
import re
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from formulas import mathml
from gerar_html import Conversor

class TestFormulas(unittest.TestCase):
    def setUp(self):
        self.conv = Conversor(set(), 'teste', Path('.'), Path('.'))

    def test_fracao_e_alt(self):
        result = mathml(r'\text{CECR} = \left[\frac{\text{vazão do efluente}}{\text{vazão do efluente} + \text{vazão de referência do corpo receptor}}\right] \times 100')
        root = ElementTree.fromstring(result)
        self.assertEqual(root[0].get('alttext'), 'CECR = [(vazão do efluente) / (vazão do efluente + vazão de referência do corpo receptor)] × 100')
        self.assertIn('<mfrac>', result)
        self.assertIn('stretchy="true"', result)

    def test_expoente_indice_raiz_soma(self):
        result = self.conv.inline(r'$\sum_{i=1}^{n} x_i^2 + \sqrt{y}$')
        for tag in ('msubsup','msqrt','∑'):
            self.assertIn(tag, result)
        self.assertNotIn('\\sqrt', result)

    def test_tabela(self):
        result = self.conv.tabela(['| Fórmula | Limite |', '| --- | --- |', r'| $D = \frac{131700000}{10^{0{,}14t}}$ | 5 |'])
        self.assertIn('<td><span class="formula" tabindex="0">', result)
        self.assertIn('<msup>', result)
        self.assertIn('<td>5</td>', result)

    def test_moedas(self):
        text = 'R$ 10,00 a R$ 20,00, US$ 300; U$S 400; Cr$ 500; 2:000$0'
        self.assertEqual(self.conv.inline(text), text)
        self.assertIn('<math ', self.conv.inline(r'R$ 10,00 e $x^2$'))
        self.assertNotIn('<math ', self.conv.inline(r'Exemplo: `$x^2$`'))

    def test_sub_sup_e_protecao_html(self):
        result = self.conv.inline('NH<sub>3</sub> & X<sup>-2</sup> < 10 <script> <sub onclick="evil">9</sub>')
        self.assertIn('NH<sub>3</sub>', result)
        self.assertIn('X<sup>-2</sup>', result)
        self.assertIn('&lt;script&gt;', result)
        self.assertIn('&lt;sub onclick=', result)
        self.assertIn('<code>&lt;sub&gt;3&lt;/sub&gt;</code>', self.conv.inline('`<sub>3</sub>`'))

    def test_comando_invalido(self):
        with self.assertRaisesRegex(ValueError, 'comando não suportado'):
            self.conv.inline(r'$\unknown{x}$')
        with self.assertRaises(ValueError):
            mathml(r'\frac{1}')

    def test_decimal_e_gregas(self):
        result = mathml(r'\alpha = 0{,}20 \times \lambda')
        self.assertIn('α = 0,20 × λ', html.unescape(result))

if __name__ == '__main__':
    unittest.main()
